"""
本地 OCR 处理模块（优先使用 macOS Vision 框架）

提供从图像字节中提取文本的函数：extract_text_from_image_bytes。
当系统不满足依赖或发生错误时，返回 None 以让上层回退到图片→LLM 的路径。
"""

from typing import Iterable, Optional
try:
    from config import Config
    OCR_FAST = getattr(Config, 'OCR_FAST', True)
    OCR_LANGS = getattr(Config, 'OCR_LANGS', ("zh-Hans", "en-US"))
except Exception:
    OCR_FAST = True
    OCR_LANGS = ("zh-Hans", "en-US")


def extract_text_from_image_bytes(image_bytes: bytes, languages: Iterable[str] = None) -> Optional[str]:
    """从内存中的图像字节提取文本。

    优先使用 macOS 的 Vision 框架（通过 pyobjc）。若不可用或失败，返回 None。

    参数:
    - image_bytes: PNG/JPEG 图像的原始字节
    - languages: 识别语言列表（默认使用配置 OCR_LANGS）
    返回:
    - 成功时返回提取的纯文本字符串；失败时返回 None
    """
    # 延迟导入，避免在非 macOS 或未安装 pyobjc 的环境下崩溃
    try:
        from Foundation import NSData
        from Vision import (
            VNRecognizeTextRequest,
            VNRequestTextRecognitionLevelAccurate,
            VNRequestTextRecognitionLevelFast,
            VNImageRequestHandler,
        )
        # 使用 Quartz 可靠构造 CGImage
        from Quartz import CGImageSourceCreateWithData, CGImageSourceCreateImageAtIndex
    except Exception:
        print("⚠️ 未检测到 pyobjc/Vision/Quartz 框架，OCR 将回退")
        return None

    try:
        # 将 bytes 转为 NSData / NSImage / CGImage
        nsdata = NSData.dataWithBytes_length_(image_bytes, len(image_bytes))
        # 通过 Quartz 从字节创建 CGImage（比 NSImage 更可靠）
        source = CGImageSourceCreateWithData(nsdata, None)
        cgimage = None
        if source is not None:
            cgimage = CGImageSourceCreateImageAtIndex(source, 0, None)
        if cgimage is None:
            print("❌ 无法从字节创建 CGImage")
            return None

        # 配置识别请求
        request = VNRecognizeTextRequest.alloc().init()
        if languages is None:
            languages = OCR_LANGS
        try:
            request.setRecognitionLanguages_(list(languages))
        except Exception:
            # 某些系统可能不支持设置语言，忽略继续
            pass
        request.setRecognitionLevel_(VNRequestTextRecognitionLevelFast if OCR_FAST else VNRequestTextRecognitionLevelAccurate)
        request.setUsesLanguageCorrection_(not OCR_FAST)

        # 执行识别
        handler = VNImageRequestHandler.alloc().initWithCGImage_options_(cgimage, {})
        ok = handler.performRequests_error_([request], None)
        if not ok:
            print("❌ Vision 文本识别执行失败")
            return None

        # 聚合结果（注意：results 是方法，需要调用）
        try:
            observations = request.results() or []
        except Exception:
            # 兼容某些绑定实现：将其作为属性尝试
            observations = getattr(request, "results", []) or []
        print(f"🔎 Vision 观察结果数量: {len(observations) if hasattr(observations, '__len__') else '未知'}")
        lines = []
        for obs in observations:
            try:
                candidates = obs.topCandidates_(1)
                if candidates and len(candidates) > 0:
                    txt = candidates[0].string().strip()
                    if txt:
                        lines.append(txt)
            except Exception:
                continue

        text = "\n".join(lines).strip()
        if not text:
            return None

        print(f"✅ OCR 提取文本长度: {len(text)}")
        return text

    except Exception as e:
        print(f"❌ OCR 处理错误: {e}")
        return None