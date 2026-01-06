import torch
from PIL import Image
from transformers import VisionEncoderDecoderModel
from transformers.models.nougat import NougatTokenizerFast
from nougat_latex.util import process_raw_latex_code
from nougat_latex import NougatLaTexProcessor
from loguru import logger


def run_nougat_latex_api(
        model: VisionEncoderDecoderModel,
        tokenizer: NougatTokenizerFast,
        latex_processor: NougatLaTexProcessor,
        img: str):
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    logger.info(f"device:{device}")

    model = model.to(device)

    image = Image.open(img)
    if not image.mode == "RGB":
        image = image.convert('RGB')

    pixel_values = latex_processor(image, return_tensors="pt").pixel_values
    task_prompt = tokenizer.bos_token
    decoder_input_ids = tokenizer(task_prompt, add_special_tokens=False, return_tensors="pt").input_ids
    with torch.no_grad():
        outputs = model.generate(
            pixel_values.to(device),
            decoder_input_ids=decoder_input_ids.to(device),
            max_length=model.decoder.config.max_length,
            early_stopping=True,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
            use_cache=True,
            num_beams=1,
            bad_words_ids=[[tokenizer.unk_token_id]],
            return_dict_in_generate=True,
            output_scores=True  # 输出每步(每个token)的分数
        )
    sequence = tokenizer.batch_decode(outputs.sequences)[0]
    sequence = sequence.replace(tokenizer.eos_token, "").replace(tokenizer.pad_token, "").replace(tokenizer.bos_token, "")
    sequence = process_raw_latex_code(sequence)

    # 计算置信度
    scores = outputs.scores  # 获取生成步骤的分数
    max_probs = []  # 保存每个概率分布中的最大值

    for i, score in enumerate(scores):
        # print(f"第{i}个token的预测分数：{score}")
        probs = torch.softmax(score, dim=-1)  # 将分数转换为概率
        # print(f"第{i}个token的预测概率分布：{probs}")
        max_prob = torch.max(probs).item()  # 取最大值
        max_probs.append(max_prob)

    avg_confidence = sum(max_probs) / len(max_probs) # 计算平均置信度

    return sequence, avg_confidence