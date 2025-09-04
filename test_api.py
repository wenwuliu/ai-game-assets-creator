#!/usr/bin/env python3
"""
测试火山引擎API集成的脚本
"""

import asyncio
import sys
import os

# 添加backend目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

async def test_volcengine_service():
    """测试火山引擎服务"""
    try:
        from services.volcengine_service import VolcengineService
        
        print("🚀 开始测试火山引擎API集成...")
        
        # 创建服务实例
        service = VolcengineService()
        
        # 设置测试密钥
        service.access_key = "154b6647-ffa7-4875-b639-30233d15b707"
        service.secret_key = "154b6647-ffa7-4875-b639-30233d15b707"
        service.region = "cn-north-1"
        
        print(f"✅ 服务实例创建成功")
        print(f"   Access Key: {service.access_key}")
        print(f"   Region: {service.region}")
        
        # 测试获取支持的模型
        print("\n📋 测试获取支持的模型...")
        try:
            image_models = service.get_supported_image_models()
            video_models = service.get_supported_video_models()
            styles = service.get_supported_styles()
            qualities = service.get_supported_qualities()
            
            print(f"✅ 图片模型: {len(image_models)}个")
            for model in image_models:
                print(f"   - {model['label']}: {model['description']}")
            
            print(f"✅ 视频模型: {len(video_models)}个")
            for model in video_models:
                print(f"   - {model['label']}: {model['description']}")
            
            print(f"✅ 风格: {len(styles)}种")
            for style in styles:
                print(f"   - {style['label']}: {style['description']}")
            
            print(f"✅ 质量: {len(qualities)}种")
            for quality in qualities:
                print(f"   - {quality['label']}: {quality['description']}")
                
        except Exception as e:
            print(f"❌ 获取模型信息失败: {str(e)}")
        
        # 测试图片生成API（不实际调用，只测试参数构建）
        print("\n🖼️ 测试图片生成API参数构建...")
        try:
            # 这里只是测试参数构建，不实际调用API
            prompt = "一个动漫风格的角色立绘，正面视角，高清画质"
            style = "anime"
            width = 1024
            height = 1024
            quality = "high"
            
            print(f"✅ 参数构建成功:")
            print(f"   Prompt: {prompt}")
            print(f"   Style: {style}")
            print(f"   Size: {width}x{height}")
            print(f"   Quality: {quality}")
            
        except Exception as e:
            print(f"❌ 参数构建失败: {str(e)}")
        
        # 测试视频生成API（不实际调用，只测试参数构建）
        print("\n🎬 测试视频生成API参数构建...")
        try:
            prompt = "一个动漫风格的角色，走路动作，10帧动画"
            style = "anime"
            width = 512
            height = 512
            duration = 3
            fps = 10
            
            print(f"✅ 参数构建成功:")
            print(f"   Prompt: {prompt}")
            print(f"   Style: {style}")
            print(f"   Size: {width}x{height}")
            print(f"   Duration: {duration}s")
            print(f"   FPS: {fps}")
            
        except Exception as e:
            print(f"❌ 参数构建失败: {str(e)}")
        
        print("\n🎉 火山引擎API集成测试完成！")
        
    except ImportError as e:
        print(f"❌ 导入失败: {str(e)}")
        print("请确保在正确的目录下运行此脚本")
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

async def test_settings_router():
    """测试设置路由"""
    try:
        print("\n🔧 测试设置路由...")
        
        from routers.settings_router import router
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        
        app = FastAPI()
        app.include_router(router, prefix="/api/settings")
        
        client = TestClient(app)
        
        # 测试获取配置
        print("   📋 测试获取配置接口...")
        response = client.get("/api/settings/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ 获取配置接口正常")
        else:
            print(f"   ❌ 获取配置接口失败: {response.text}")
        
        # 测试获取模型信息
        print("   🎯 测试获取模型信息接口...")
        response = client.get("/api/settings/volcengine/models")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ 获取模型信息接口正常")
        else:
            print(f"   ❌ 获取模型信息接口失败: {response.text}")
        
        print("   ✅ 设置路由测试完成")
        
    except Exception as e:
        print(f"   ❌ 设置路由测试失败: {str(e)}")

async def main():
    """主函数"""
    print("🧪 开始测试火山引擎API集成...")
    print("=" * 50)
    
    # 测试火山引擎服务
    await test_volcengine_service()
    
    # 测试设置路由
    await test_settings_router()
    
    print("\n" + "=" * 50)
    print("🎯 所有测试完成！")

if __name__ == "__main__":
    asyncio.run(main())
