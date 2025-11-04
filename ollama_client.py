import requests
import base64
import json
from config import Config

class OllamaClient:
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url
        # 图像模型（用于回退）
        self.model = Config.OLLAMA_MODEL if hasattr(Config, 'OLLAMA_MODEL') else "llava"
        # 文本翻译模型（用于 OCR→文本 翻译）
        self.text_model = getattr(Config, 'OLLAMA_TEXT_MODEL', None)

    def _list_models(self):
        """获取 Ollama 中当前可用的模型标签列表"""
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if r.status_code == 200:
                data = r.json()
                models = data.get("models", [])
                names = [m.get("name") for m in models if m.get("name")]
                return names
        except Exception:
            pass
        return []

    def _pick_text_model(self):
        """挑选一个可用的文本模型（带 instruct），优先使用配置指定的模型"""
        available = self._list_models()
        # 若配置模型在可用列表中，直接使用
        if self.text_model and self.text_model in available:
            return self.text_model
        # 否则优先挑选包含 instruct 的模型
        candidates = [m for m in available if "instruct" in m.lower()]
        # 排除明显的多模态/非文本模型
        exclude = ("llava", "clip", "vision")
        candidates = [m for m in candidates if not any(x in m.lower() for x in exclude)]
        if candidates:
            # 选择第一个候选
            return candidates[0]
        # 如果没有 instruct，退而求其次选择任意非 llava 的模型
        for m in available:
            if not any(x in m.lower() for x in exclude):
                return m
        # 最后回退到图像模型（通常不理想，但保证不崩）
        return self.model
        
    def process_image(self, image_bytes):
        """处理图片并获取翻译结果"""
        try:
            print(f"🔄 开始处理内存中的图片数据")
            
            # 编码图片
            image_data = base64.b64encode(image_bytes).decode('utf-8')
            
            # 构建请求
            payload = {
                "model": self.model,
                "prompt": "请用中文详细解释图片中的内容，直接返回解释结果，不需要添加任何额外的反问",
                "images": [image_data],
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 500
                }
            }
            
            print("📡 发送请求到Ollama...")
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60  # 增加超时时间
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get("response", "翻译失败")
                print("✅ 收到Ollama响应")
                return response_text
            else:
                error_msg = f"API请求失败: {response.status_code}"
                print(f"❌ {error_msg}")
                return error_msg
                
        except requests.exceptions.Timeout:
            error_msg = "请求超时，请检查Ollama服务状态"
            print(f"❌ {error_msg}")
            return error_msg
        except Exception as e:
            error_msg = f"处理错误: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg

    def translate_text(self, text: str):
        """使用文本模型翻译纯文本，速度更快"""
        try:
            model = self._pick_text_model() or self.model
            print(f"📄 使用文本模型翻译，模型: {model}")
            payload = {
                "model": model,
                "prompt": (
                    "你是一个专业的翻译器。请将下面的内容准确翻译为中文，"
                    "保留原有段落和列表结构，不要添加解释或标注：\n\n" + text
                ),
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "num_predict": 800
                }
            }

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                response_text = result.get("response", "翻译失败")
                print("✅ 收到文本翻译响应")
                return response_text
            else:
                # 如果 404，尝试选择其他可用模型重试一次
                if response.status_code == 404:
                    alt_model = self._pick_text_model()
                    if alt_model and alt_model != model:
                        print(f"🔁 模型 {model} 不可用，改用 {alt_model} 重试")
                        payload["model"] = alt_model
                        response2 = requests.post(
                            f"{self.base_url}/api/generate",
                            json=payload,
                            timeout=60
                        )
                        if response2.status_code == 200:
                            result = response2.json()
                            response_text = result.get("response", "翻译失败")
                            print("✅ 文本翻译重试成功")
                            return response_text
                error_msg = f"API请求失败: {response.status_code}"
                print(f"❌ {error_msg}")
                return error_msg
        except requests.exceptions.Timeout:
            error_msg = "请求超时，请检查Ollama服务状态"
            print(f"❌ {error_msg}")
            return error_msg
        except Exception as e:
            error_msg = f"处理错误: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg
            
    def test_connection(self):
        """测试Ollama连接"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                print("✅ Ollama连接正常")
                return True
            else:
                print("❌ Ollama连接失败")
                return False
        except Exception as e:
            print(f"❌ Ollama 请求失败: {e}")
            return "翻译失败"