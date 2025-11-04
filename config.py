class Config:
    # Ollama配置
    OLLAMA_BASE_URL = "http://localhost:11434"
    OLLAMA_MODEL = "llava"  # 图像理解模型（用于回退）
    OLLAMA_TEXT_MODEL = "qwen2.5:1.8b-instruct"  # 文本翻译模型，轻量更快
    USE_OCR_FIRST = True  # 是否优先走 OCR→文本翻译 的根本优化路径
    OCR_FAST = True  # OCR 优先快速模式（关闭语言纠错以提速）
    OCR_LANGS = ["zh-Hans", "en-US"]  # OCR 语言集合
    
    # 截图配置
    CAPTURE_INTERVAL = 2  # 秒
    IMAGE_QUALITY = 0.9
    
    # UI配置
    OVERLAY_OPACITY = 0.3
    SELECTION_COLOR = (0, 122, 255)  # 蓝色
    PANEL_WIDTH = 300