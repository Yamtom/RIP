"""Binoculars-детектор тексту, написаного мовною моделлю, для відеокарти на 12 ГБ.

Метод (Hans et al., 2024): дві мовні моделі з однаковим токенайзером, «спостерігач»
(базова) і «виконавець» (instruct). Оцінка = ppl / x_ppl, де
  ppl   — середня від'ємна логарифмічна ймовірність наступного токена за виконавцем;
  x_ppl — середня крос-ентропія між розподілом спостерігача й логарифмами виконавця.
Чим нижча оцінка, тим ймовірніше, що текст написала модель.

Власна реалізація замість правки чужого detector.py: квантизація 4-bit тримається
в одному місці, а пара моделей задається аргументами.
Імпорт torch і transformers відкладено, щоб решту інструментів можна було
запускати без GPU-середовища.
"""
from __future__ import annotations

DEFAULT_OBSERVER = "Qwen/Qwen2.5-3B"
DEFAULT_PERFORMER = "Qwen/Qwen2.5-3B-Instruct"


class Binoculars:
    def __init__(self, observer: str = DEFAULT_OBSERVER, performer: str = DEFAULT_PERFORMER,
                 quant: str = "4bit", max_tokens: int = 512, min_tokens: int = 24):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        if not torch.cuda.is_available():
            raise RuntimeError("CUDA недоступна: встановіть torch із CUDA (див. setup_windows.ps1)")
        self.torch = torch
        self.max_tokens = max_tokens
        self.min_tokens = min_tokens
        self.observer_name = observer
        self.performer_name = performer
        self.tokenizer = AutoTokenizer.from_pretrained(observer)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        perf_tok = AutoTokenizer.from_pretrained(performer)
        if perf_tok.get_vocab() != self.tokenizer.get_vocab():
            raise ValueError("Спостерігач і виконавець мають різні токенайзери; метод не застосовний")

        kwargs: dict = {"device_map": {"": 0}}
        if quant == "4bit":
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True)
        elif quant == "8bit":
            kwargs["quantization_config"] = BitsAndBytesConfig(load_in_8bit=True)
        elif quant == "fp16":
            kwargs["torch_dtype"] = torch.float16
        else:
            raise ValueError("quant має бути 4bit, 8bit або fp16")
        self.observer = AutoModelForCausalLM.from_pretrained(observer, **kwargs).eval()
        self.performer = AutoModelForCausalLM.from_pretrained(performer, **kwargs).eval()

    def token_count(self, text: str) -> int:
        return len(self.tokenizer(text, add_special_tokens=False).input_ids)

    def score(self, text: str) -> float | None:
        """Повертає оцінку Binoculars або None, якщо текст закороткий."""
        torch = self.torch
        enc = self.tokenizer(text, return_tensors="pt", truncation=True,
                             max_length=self.max_tokens).to("cuda:0")
        n = enc.input_ids.shape[1]
        if n < self.min_tokens:
            return None
        with torch.no_grad():
            obs = self.observer(**enc).logits[0, :-1].float()
            perf = self.performer(**enc).logits[0, :-1].float()
            if obs.shape != perf.shape:
                raise ValueError("Розмірності логітів не збігаються (різний словник)")
            target = enc.input_ids[0, 1:]
            logp_perf = torch.log_softmax(perf, dim=-1)
            ppl = -logp_perf.gather(-1, target[:, None]).mean()
            x_ppl = -(torch.softmax(obs, dim=-1) * logp_perf).sum(-1).mean()
        return float(ppl / x_ppl)

    def generate(self, messages: list[dict], max_new_tokens: int = 300, temperature: float = 0.7) -> str:
        """Відповідь виконавця (instruct-моделі) для режиму пропозицій."""
        torch = self.torch
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        enc = self.tokenizer(prompt, return_tensors="pt").to("cuda:0")
        with torch.no_grad():
            out = self.performer.generate(**enc, max_new_tokens=max_new_tokens, do_sample=True,
                                          temperature=temperature, top_p=0.9)
        return self.tokenizer.decode(out[0, enc.input_ids.shape[1]:], skip_special_tokens=True).strip()
