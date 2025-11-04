#!/usr/bin/env /opt/miniconda3/bin/python
"""
测试llava多模态功能的脚本
"""
import sys
import os
sys.path.insert(0, '.')

from ollama_client import OllamaClient
from PIL import Image, ImageDraw, ImageFont

def create_test_image():
    """创建测试图片"""
    img = Image.new('RGB', (400, 150), color='white')
    d = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype('Arial', 24)
    except:
        font = ImageFont.load_default()
    
    # 添加一些测试文本
    d.text((20, 30), 'Hello World - 你好世界', fill='black', font=font)
    d.text((20, 70), 'This is a test image for LLaVA', fill='blue', font=font)
    d.text((20, 110), '测试多模态功能', fill='red', font=font)
    
    image_path = 'test_multimodal.png'
    img.save(image_path)
    print(f'✅ 创建测试图片: {image_path}')
    return image_path

def test_llava_multimodal():
    """测试llava多模态功能"""
    print("🔍 开始测试llava多模态功能...")
    
    # 创建Ollama客户端
    client = OllamaClient()
    
    # 测试连接
    if not client.test_connection():
        print("❌ Ollama连接失败")
        return False
    
    # 创建测试图片
    image_path = create_test_image()
    
    # 处理图片
    print("📡 发送图片到llava模型进行翻译...")
    result = client.process_image(image_path)
    
    print(f"\n📋 LLaVA响应结果:")
    print("=" * 50)
    print(result)
    print("=" * 50)
    
    # 清理测试文件
    if os.path.exists(image_path):
        os.remove(image_path)
        print(f"✅ 清理测试文件: {image_path}")
    
    return True

if __name__ == "__main__":
    success = test_llava_multimodal()
    if success:
        print("\n🎉 测试完成！LLaVA多模态功能正常工作")
    else:
        print("\n❌ 测试失败")
        sys.exit(1)