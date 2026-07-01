import os
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

def convert_to_onnx():
    # 1. 경로 설정
    current_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(current_dir, "model_artifacts")
    os.makedirs(output_dir, exist_ok=True)
    
    onnx_path = os.path.join(output_dir, "sentiment_int8.onnx")
    model_name = "daekeun-ml/koelectra-small-v3-nsmc"

    print("⏳ 모델 및 토크나이저 다운로드 중...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    
    # 로컬 오프라인 실행을 위해 토크나이저 미리 저장
    tokenizer.save_pretrained(output_dir)

    print("⏳ ONNX 포맷 변환 시작...")
    # 더미 입력 생성 (배치 사이즈 1, 문장 길이 128)
    dummy_input = torch.ones(1, 128, dtype=torch.long)
    
    # ONNX 내보내기
    torch.onnx.export(
        model,
        (dummy_input, dummy_input),  # input_ids, attention_mask
        onnx_path,
        input_names=["input_ids", "attention_mask"],
        output_names=["logits"],
        dynamic_axes={
            "input_ids": {0: "batch_size", 1: "sequence_length"},
            "attention_mask": {0: "batch_size", 1: "sequence_length"},
            "logits": {0: "batch_size"}
        },
        opset_version=14
    )
    print(f"✅ ONNX 변환 완료! 저장 경로: {onnx_path}")

if __name__ == "__main__":
    convert_to_onnx()