"""
YOLOv10 检测服务
将 weights/best.pt 替换为实际模型路径，或通过「上传模型」接口激活。
"""
import os
import shutil
from dataclasses import dataclass, asdict
from typing import List, Tuple

_model = None
_model_path: str = ""


@dataclass
class Box:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_name: str = ""  # 类别名称


def get_model():
    """懒加载模型，优先使用 weights/best.pt"""
    global _model, _model_path
    if _model is not None:
        return _model

    default_path = os.path.join("weights", "best.pt")
    if os.path.exists(default_path):
        try:
            from ultralytics import YOLO
            _model = YOLO(default_path)
            _model_path = default_path
            print(f"[YOLO] 已加载模型: {default_path}")
        except Exception as e:
            print(f"[YOLO] 模型加载失败: {e}")
    return _model


def reload_model(path: str):
    """热重载模型（切换模型时调用）"""
    global _model, _model_path
    try:
        from ultralytics import YOLO
        _model = YOLO(path)
        _model_path = path
        print(f"[YOLO] 已切换模型: {path}")
    except Exception as e:
        print(f"[YOLO] 模型切换失败: {e}")
        _model = None


def run_detection(image_path: str, output_path: str) -> Tuple[List[Box], float]:
    """图片检测"""
    model = get_model()

    if model is not None:
        print(f"[YOLO] 开始图片检测，使用模型: {_model_path}")
        results = model(image_path)
        boxes: List[Box] = []
        for r in results:
            for box in r.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                cls_name = model.names[cls_id] if hasattr(model, 'names') else str(cls_id)
                boxes.append(Box(x1=x1, y1=y1, x2=x2, y2=y2, confidence=conf, class_name=cls_name))
                print(f"[YOLO] 检测到: {cls_name}, 置信度: {conf:.2f}")
        results[0].save(output_path)
        print(f"[YOLO] 图片检测完成，共检测到 {len(boxes)} 个目标")
    else:
        # 模型未加载，复制原图（开发调试）
        print("[YOLO] 警告: 模型未加载，复制原图")
        shutil.copy(image_path, output_path)
        boxes = []

    confidence_avg = sum(b.confidence for b in boxes) / len(boxes) if boxes else 0.0
    return boxes, confidence_avg


def run_video_detection(video_path: str, output_path: str) -> Tuple[List[Box], float]:
    """
    视频检测：逐帧检测，汇总所有帧的检测框，输出带标注的视频。
    返回所有帧中置信度最高的一批框（去重）和平均置信度。
    """
    model = get_model()

    if model is None:
        # 模型未加载，直接复制原视频
        print("[YOLO] 警告: 模型未加载，复制原视频")
        shutil.copy(video_path, output_path)
        return [], 0.0

    print(f"[YOLO] 开始视频检测，使用模型: {_model_path}")
    
    try:
        import cv2
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        fourcc = cv2.VideoWriter_fourcc(*"avc1")  # H.264 编码，浏览器兼容性更好
        out = cv2.VideoWriter(output_path, fourcc, fps, (w, h))

        all_boxes: List[Box] = []
        frame_idx = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # 每隔 5 帧检测一次，减少耗时
            if frame_idx % 5 == 0:
                results = model(frame)
                for r in results:
                    for box in r.boxes:
                        x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
                        conf = float(box.conf[0])
                        cls_id = int(box.cls[0])
                        cls_name = model.names[cls_id] if hasattr(model, 'names') else str(cls_id)
                        all_boxes.append(Box(x1=x1, y1=y1, x2=x2, y2=y2, confidence=conf, class_name=cls_name))
                        # 在帧上绘制框
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 230, 118), 2)
                        cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1, y1 - 5),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 230, 118), 1)

            out.write(frame)
            frame_idx += 1

        cap.release()
        out.release()
        
        print(f"[YOLO] 视频检测完成，共处理 {frame_idx} 帧，检测到 {len(all_boxes)} 个目标")

    except Exception as e:
        print(f"[YOLO] 视频检测失败: {e}")
        shutil.copy(video_path, output_path)
        return [], 0.0

    confidence_avg = sum(b.confidence for b in all_boxes) / len(all_boxes) if all_boxes else 0.0
    return all_boxes, confidence_avg
