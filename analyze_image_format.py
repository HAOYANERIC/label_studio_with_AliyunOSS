#!/usr/bin/env python3
"""
分析 sample_records.json 中 image 字段的格式，并尝试转换为可查看的图片
"""

import json
import ast
import os
from pathlib import Path

def analyze_image_format(image_str):
    """分析 image 字段的格式"""
    print("=" * 80)
    print("分析 image 字段格式")
    print("=" * 80)
    print(f"类型: {type(image_str)}")
    print(f"长度: {len(image_str)} 字符")
    print(f"前200个字符: {image_str[:200]}")
    print(f"后200个字符: {image_str[-200:]}")
    print()
    
    # 检查是否是 URL
    if image_str.startswith('http://') or image_str.startswith('https://'):
        print("格式: URL")
        return 'url', image_str
    
    # 检查是否是 base64
    if image_str.startswith('data:image'):
        print("格式: Base64 Data URL")
        return 'base64', image_str
    
    # 检查是否是 Python dict 字符串表示
    if image_str.startswith("{'bytes':") or image_str.startswith('{"bytes":'):
        print("格式: Python dict 字符串表示（包含 bytes 对象）")
        return 'dict_str', image_str
    
    # 检查是否直接是 base64 编码
    try:
        import base64
        decoded = base64.b64decode(image_str)
        if decoded[:4] == b'\x89PNG' or decoded[:2] == b'\xff\xd8':
            print("格式: Base64 编码的图片数据")
            return 'base64_raw', image_str
    except:
        pass
    
    print("格式: 未知")
    return 'unknown', image_str


def parse_dict_string(image_str):
    """解析 Python dict 字符串表示，提取 bytes 数据"""
    try:
        # 使用 ast.literal_eval 安全地解析字符串
        # 但需要先处理 bytes 对象
        # 方法1: 直接使用 eval（不推荐，但这里数据是可信的）
        parsed = eval(image_str)
        
        if isinstance(parsed, dict) and 'bytes' in parsed:
            image_bytes = parsed['bytes']
            if isinstance(image_bytes, bytes):
                return image_bytes
            elif isinstance(image_bytes, str):
                # 如果是字符串，尝试解码
                return image_bytes.encode('latin-1')
    except Exception as e:
        print(f"使用 eval 解析失败: {e}")
    
    # 方法2: 手动解析
    try:
        # 查找 bytes 对象的位置
        if "{'bytes': b'" in image_str or '{"bytes": b"' in image_str:
            # 提取 b'...' 部分
            start_idx = image_str.find("b'")
            if start_idx == -1:
                start_idx = image_str.find('b"')
            if start_idx != -1:
                # 找到对应的结束引号
                quote_char = image_str[start_idx + 1]
                content_start = start_idx + 2
                content_end = image_str.rfind(quote_char)
                if content_end > content_start:
                    bytes_str = image_str[content_start:content_end]
                    # 解码转义序列
                    # 使用 codecs.decode 或手动处理
                    import codecs
                    try:
                        # 尝试使用 unicode_escape 解码
                        decoded = codecs.decode(bytes_str, 'unicode_escape')
                        # 然后编码为 latin-1 以保持字节值
                        return decoded.encode('latin-1')
                    except:
                        # 如果失败，尝试直接处理
                        return bytes_str.encode('latin-1')
    except Exception as e:
        print(f"手动解析失败: {e}")
    
    return None


def convert_to_image(image_bytes, output_path):
    """将 bytes 数据保存为图片文件"""
    try:
        # 检查文件头，确定图片格式
        if image_bytes[:4] == b'\x89PNG':
            ext = '.png'
            print(f"检测到 PNG 格式")
        elif image_bytes[:2] == b'\xff\xd8':
            ext = '.jpg'
            print(f"检测到 JPEG 格式")
        elif image_bytes[:6] in [b'GIF87a', b'GIF89a']:
            ext = '.gif'
            print(f"检测到 GIF 格式")
        else:
            ext = '.png'  # 默认使用 PNG
            print(f"未知格式，尝试保存为 PNG")
        
        # 确保输出路径有正确的扩展名
        output_path = str(output_path)
        if not output_path.endswith(ext):
            output_path = output_path.rsplit('.', 1)[0] + ext
        
        # 保存文件
        with open(output_path, 'wb') as f:
            f.write(image_bytes)
        
        file_size = os.path.getsize(output_path)
        print(f"图片已保存: {output_path} ({file_size} bytes)")
        return output_path
    except Exception as e:
        print(f"保存图片失败: {e}")
        return None


def main():
    # 读取 sample_records.json
    json_path = Path(__file__).parent / 'sample_records.json'
    print(f"读取文件: {json_path}")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        records = json.load(f)
    
    print(f"找到 {len(records)} 条记录\n")
    
    # 创建输出目录
    output_dir = Path(__file__).parent / 'extracted_images'
    output_dir.mkdir(exist_ok=True)
    print(f"输出目录: {output_dir}\n")
    
    # 分析第一条记录的 image 字段
    if records:
        first_record = records[0]
        image_str = first_record.get('image', '')
        question_id = first_record.get('question_id', 'unknown')
        
        print(f"分析记录: {question_id}")
        format_type, format_data = analyze_image_format(image_str)
        
        # 根据格式类型处理
        image_bytes = None
        
        if format_type == 'dict_str':
            print("\n尝试解析 dict 字符串...")
            image_bytes = parse_dict_string(image_str)
            
            if image_bytes:
                print(f"成功提取 bytes 数据，长度: {len(image_bytes)} bytes")
                print(f"前16字节（十六进制）: {image_bytes[:16].hex()}")
                print(f"前16字节（ASCII）: {image_bytes[:16]}")
            else:
                print("解析失败")
        elif format_type == 'base64_raw':
            import base64
            image_bytes = base64.b64decode(format_data)
        elif format_type == 'base64':
            # 处理 data:image/png;base64,... 格式
            import base64
            if ',' in format_data:
                header, data = format_data.split(',', 1)
                image_bytes = base64.b64decode(data)
            else:
                image_bytes = base64.b64decode(format_data)
        elif format_type == 'url':
            print("这是 URL，需要下载")
            # 可以在这里添加下载逻辑
            return
        
        # 如果成功提取了 bytes，保存为图片
        if image_bytes:
            output_path = output_dir / f"{question_id}.png"
            saved_path = convert_to_image(image_bytes, output_path)
            
            if saved_path:
                print(f"\n✓ 成功！图片已保存到: {saved_path}")
                print(f"  你可以使用图片查看器打开它")
        
        # 处理所有记录
        print("\n" + "=" * 80)
        print("处理所有记录...")
        print("=" * 80)
        
        success_count = 0
        for i, record in enumerate(records, 1):
            image_str = record.get('image', '')
            question_id = record.get('question_id', f'record_{i}')
            
            if not image_str:
                print(f"[{i}/{len(records)}] {question_id}: 跳过（无 image 字段）")
                continue
            
            format_type, _ = analyze_image_format(image_str)
            
            if format_type == 'dict_str':
                image_bytes = parse_dict_string(image_str)
                if image_bytes:
                    output_path = output_dir / f"{question_id}.png"
                    saved_path = convert_to_image(image_bytes, output_path)
                    if saved_path:
                        success_count += 1
                        print(f"[{i}/{len(records)}] {question_id}: ✓")
                    else:
                        print(f"[{i}/{len(records)}] {question_id}: ✗ 保存失败")
                else:
                    print(f"[{i}/{len(records)}] {question_id}: ✗ 解析失败")
            else:
                print(f"[{i}/{len(records)}] {question_id}: ✗ 不支持的格式: {format_type}")
        
        print(f"\n完成！成功提取 {success_count}/{len(records)} 张图片")


if __name__ == '__main__':
    main()

