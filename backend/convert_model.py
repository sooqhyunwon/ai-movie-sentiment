import os
from optimum.onnxruntime import ORTModelForSequenceClassification
from transformers import AutoTokenizer
from onnxruntime.quantization import quantize_dynamic, QuantType

def main():
    model_id = "daekeun-ml/koelectra-small-v3-nsmc"
    # 상대 경로를 지정하여 backend 폴더 내부의 model_artifacts에 안전하게 저장되도록 설정
    current_dir = os.path.dirname(os.path.abspath(__file__))
    save_dir = os.path.join(current_dir, "model_artifacts")

    # 1. Hugging Face에서 ONNX 기본 포맷으로 다운로드 및 변환
    print("⏳ Hugging Face에서 모델 다운로드 및 기본 ONNX 변환 중...")
    model = ORTModelForSequenceClassification.from_pretrained(model_id, export=True)
    tokenizer = AutoTokenizer.from_pretrained(model_id)

    model.save_pretrained(save_dir)
    tokenizer.save_pretrained(save_dir)

    # 2. INT8 동적 양자화 적용 (용량 약 4배 감소, 추론 속도 향상)
    model_path = os.path.join(save_dir, "model.onnx")
    quantized_path = os.path.join(save_dir, "sentiment_int8.onnx")

    print("⏳ INT8 동적 양자화(Dynamic Quantization) 적용 중...")
    quantize_dynamic(
        model_input=model_path,
        model_output=quantized_path,
        weight_type=QuantType.QUInt8
    )
    print("✅ ONNX INT8 양자화 모델 변환 최종 완료!")

if __name__ == "__main__":
    main()