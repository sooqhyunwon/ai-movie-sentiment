import os
from optimum.onnxruntime import ORTModelForSequenceClassification
from transformers import AutoTokenizer
from onnxruntime.quantization import quantize_dynamic, QuantType

model_id = "daekeun-ml/koelectra-small-v3-nsmc"
save_dir = "./backend/model_artifacts"

# 1. Hugging Face에서 ONNX 기본 포맷으로 다운로드 및 변환
model = ORTModelForSequenceClassification.from_pretrained(model_id, export=True)
tokenizer = AutoTokenizer.from_pretrained(model_id)

model.save_pretrained(save_dir)
tokenizer.save_pretrained(save_dir)

# 2. INT8 동적 양자화(Dynamic Quantization) 적용 (용량 약 4배 감소, 추론 속도 향상)
model_path = os.path.join(save_dir, "model.onnx")
quantized_path = os.path.join(save_dir, "sentiment_int8.onnx")

quantize_dynamic(
    model_input=model_path,
    model_output=quantized_path,
    weight_type=QuantType.QUInt8
)
print("ONNX INT8 양자화 모델 변환 완료!")