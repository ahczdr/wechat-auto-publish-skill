---
name: wechat-auto-publish
description: "微信公众号自动运营一条龙技能：选题→搜索→洗稿→配图→发草稿箱。支持AI科普、新闻资讯等多种内容风格。"
version: 1.0.0
author: 清溪
license: MIT
metadata:
  hermes:
    tags: [wechat, weixin, content, publishing, automation, ai-writing]
    homepage: https://github.com/user/wechat-auto-publish
---

# 微信公众号自动运营 (wechat-auto-publish)

一套完整的微信公众号自动化运营系统，支持从选题到发布的全流程自动化。

## 功能特性

### 核心工作流
1. **智能选题** — 给定方向，自动搜索全网最新资讯
2. **内容生成** — AI 洗稿，支持多种风格（科普、故事、评论等）
3. **自动配图** — 生成封面图、数据可视化表格
4. **一键发布** — 自动上传到微信公众号草稿箱

### 支持的内容风格
- **科普风格** — 深入浅出，有温度，故事化叙述
- **新闻风格** — 客观准确，数据支撑，时效性强
- **评论风格** — 观点鲜明，论据充分，引发思考
- **教程风格** — 步骤清晰，图文并茂，易于跟随

### 技术能力
- ✅ 微信公众号 API 全接口支持
- ✅ 自动 Token 管理和刷新
- ✅ IP 白名单自动重试
- ✅ 中文内容正确编码
- ✅ 微信兼容的 HTML/CSS 样式
- ✅ 封面图自动生成
- ✅ Tavily 搜索 API 集成

## 快速开始

### 前置条件

1. **微信公众号**（订阅号或服务号）
2. **公众号 AppID 和 AppSecret**
3. **Tavily API Key**（用于搜索，免费额度 1000 次/月）

### 第一步：获取微信公众号凭证

1. 登录 [微信公众平台](https://mp.weixin.qq.com/)
2. 进入 **开发 → 基本配置**
3. 记录 **AppID** 和 **AppSecret**
4. 在 **IP 白名单** 中添加你的服务器 IP

### 第二步：获取 Tavily API Key

1. 访问 [tavily.com](https://tavily.com)
2. 注册账号（支持 Google 一键登录）
3. 在 Dashboard 获取 API Key（格式：`tvly-xxxxxxx`）

### 第三步：配置 Hermes

```bash
# 设置 Tavily API Key
hermes config set TAVILY_API_KEY tvly-你的key

# 设置微信公众号凭证（在 .env 文件中）
echo "WECHAT_APPID=wx你的appid" >> ~/.hermes/.env
echo "WECHAT_APPSECRET=你的appsecret" >> ~/.hermes/.env
```

### 第四步：安装技能

```bash
hermes skills install wechat-auto-publish
```

## 使用方法

### 基本用法

直接告诉 AI 你想写什么：

```
写一篇关于 DeepSeek 降价的科普文章
```

```
搜一下小米大模型的最新新闻，写篇文章发草稿箱
```

```
帮我写一篇 OpenAI Codex 的评测，要有人情味
```

### 工作流程

1. **选题阶段**
   - 告诉 AI 你想写什么方向
   - AI 会搜索全网最新资讯
   - 给出 10 篇相关文章推荐

2. **内容生成**
   - AI 分析文章核心观点
   - 按照指定风格重新撰写
   - 加入个性化元素和数据支撑

3. **配图处理**
   - 自动生成封面图
   - 数据表格可视化
   - 微信兼容的 HTML/CSS 样式

4. **发布到草稿箱**
   - 自动上传到微信公众号
   - 返回草稿 ID 供预览
   - 支持手动发布或定时发布

### 高级用法

#### 指定风格

```
用科普风格写一篇关于 AI Agent 的文章
```

```
写一篇评论风格的文章，分析 DeepSeek 的价格战
```

#### 批量生成

```
帮我写三篇文章：
1. DeepSeek 降价分析
2. 小米大模型评测
3. OpenAI Codex 使用教程
```

#### 修改已发布文章

```
把草稿箱里那篇 DeepSeek 文章的标题改一下
```

## 配置说明

### 配置文件位置

```
~/.hermes/skills/wechat-auto-publish/
├── SKILL.md           # 技能说明
├── config.json        # 微信公众号配置
└── scripts/
    └── wechat_client.py  # API 客户端
```

### config.json 配置项

```json
{
  "appid": "wx你的appid",
  "appsecret": "你的appsecret",
  "author": "作者名",
  "account_name": "公众号名称",
  "cover_media_id": ""
}
```

### 环境变量

| 变量名 | 说明 | 必需 |
|--------|------|------|
| `TAVILY_API_KEY` | Tavily 搜索 API Key | 是 |
| `WECHAT_APPID` | 微信公众号 AppID | 否（可放 config.json） |
| `WECHAT_APPSECRET` | 微信公众号 AppSecret | 否（可放 config.json） |

## API 客户端

### 命令行用法

```bash
# 测试连接
python3 scripts/wechat_client.py test_token

# 上传封面图
python3 scripts/wechat_client.py upload_cover --image cover.jpg

# 上传文章图片
python3 scripts/wechat_client.py upload_img --image photo.jpg

# 新建草稿
python3 scripts/wechat_client.py add_draft \
  --title "文章标题" \
  --digest "文章摘要" \
  --content article.html \
  --image 封面media_id

# 查看草稿列表
python3 scripts/wechat_client.py batchget

# 获取草稿详情
python3 scripts/wechat_client.py get_draft --media-id 草稿ID

# 更新草稿
python3 scripts/wechat_client.py update_draft \
  --media-id 草稿ID \
  --title "新标题" \
  --content article.html

# 发布草稿
python3 scripts/wechat_client.py publish --media-id 草稿ID

# 删除草稿
python3 scripts/wechat_client.py delete_draft --media-id 草稿ID
```

### Python API

```python
from scripts.wechat_client import WeChatClient, build_article

# 初始化客户端
client = WeChatClient(appid, appsecret)

# 获取 Token
token = client.get_token()

# 上传图片
image_url = client.upload_image("photo.jpg")
media_id = client.upload_material("cover.jpg")

# 构建文章
article = build_article(
    title="文章标题",
    content_html="<p>文章内容</p>",
    digest="文章摘要",
    author="作者",
    thumb_media_id=media_id
)

# 创建草稿
draft_id = client.add_draft([article])

# 发布草稿
result = client.publish_draft(draft_id)
```

## 微信公众号 IP 白名单

### 问题描述

微信公众号 API 要求调用方 IP 在白名单中。如果 IP 不在白名单，会返回错误：

```
errcode: 40164, errmsg: invalid ip xxx.xxx.xxx.xxx, not in whitelist
```

### 解决方案

1. **查看当前 IP**
   ```bash
   curl -s ifconfig.me
   ```

2. **添加到白名单**
   - 登录微信公众平台
   - 进入 **开发 → 基本配置**
   - 在 **IP 白名单** 中添加 IP

3. **使用 CIDR 范围**（如果 IP 不固定）
   ```
   192.168.1.0/24
   ```

4. **自动重试机制**
   客户端内置 IP 白名单自动重试，最多重试 10 次

### 常见 IP 来源

| 网络环境 | IP 特征 |
|----------|---------|
| 家庭宽带 | 固定或动态公网 IP |
| 公司网络 | 多个出口 IP，需全部添加 |
| 云服务器 | 固定公网 IP |
| WSL/容器 | 可能使用宿主机 IP |

## 内容风格指南

### 科普风格

**特点：**
- 深入浅出，通俗易懂
- 有温度，有人情味
- 故事化叙述，引人入胜
- 数据支撑，有说服力

**示例开头：**
```
前几天和朋友聊天，他突然问我："小米也做大模型了？"我说是啊，还开源了。他一脸不信："小米不是做手机的吗？"
```

**适用场景：**
- 技术科普
- 产品介绍
- 行业分析

### 新闻风格

**特点：**
- 客观准确，事实为本
- 数据支撑，有据可查
- 时效性强，关注热点
- 结构清晰，重点突出

**示例开头：**
```
2026年5月，OpenAI 发布了最新的 GPT-5.5 模型，这是继 GPT-5 之后的又一次重大升级。
```

**适用场景：**
- 行业新闻
- 产品发布
- 政策解读

### 评论风格

**特点：**
- 观点鲜明，立场明确
- 论据充分，逻辑严密
- 引发思考，促进行动
- 有深度，有见解

**示例开头：**
```
DeepSeek 的降价，表面上是价格战，实际上是 AI 民主化的关键一步。
```

**适用场景：**
- 行业评论
- 趋势分析
- 观点表达

## 数据可视化

### 微信兼容的 HTML/CSS

微信公众号编辑器支持有限的 HTML/CSS，以下是可以使用的样式：

#### 表格

```html
<table style="width: 100%; border-collapse: collapse; margin: 15px 0;">
<tr>
<th style="padding: 8px; border: 1px solid #ddd; background: #f5f5f5;">标题</th>
</tr>
<tr>
<td style="padding: 8px; border: 1px solid #ddd;">内容</td>
</tr>
</table>
```

#### 文字样式

```html
<p style="font-size: 16px; line-height: 1.8; color: #333; text-indent: 2em;">
段落内容
</p>

<strong style="color: #e94560;">重点文字</strong>

<h2 style="font-size: 20px; color: #222; margin: 30px 0 15px; border-left: 4px solid #e94560; padding-left: 12px;">
小标题
</h2>
```

#### 分隔线

```html
<hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
```

### 不支持的样式

以下样式在微信中**不生效**：
- `display: flex`
- `background: linear-gradient(...)`
- `border-radius`
- `box-shadow`
- `position: absolute/fixed`

## 封面图生成

### 自动生成

客户端使用 PIL 库生成封面图：

```python
from PIL import Image, ImageDraw, ImageFont

# 创建 900x500 封面图
img = Image.new('RGB', (900, 500), (26, 26, 46))
draw = ImageDraw.Draw(img)

# 添加渐变背景
for y in range(500):
    r = int(26 + (15 - 26) * y / 500)
    g = int(26 + (33 - 26) * y / 500)
    b = int(46 + (62 - 46) * y / 500)
    draw.line([(0, y), (900, y)], fill=(r, g, b))

# 添加文字
draw.text((450, 200), "标题", fill=(255, 255, 255), anchor="mm")

# 保存
img.save("cover.jpg", quality=90)
```

### 封面图规格

- **尺寸**：900 x 500 像素
- **格式**：JPG 或 PNG
- **大小**：不超过 2MB
- **内容**：简洁明了，突出主题

## 故障排除

### 问题 1：中文乱码

**症状**：文章内容显示为乱码

**原因**：JSON 编码时使用了 ASCII 转义

**解决**：
```python
# 错误 ❌
json.dumps(payload)  # ensure_ascii=True（默认）

# 正确 ✅
json.dumps(payload, ensure_ascii=False).encode('utf-8')
```

### 问题 2：IP 白名单错误

**症状**：`errcode: 40164, invalid ip`

**解决**：
1. 检查当前 IP：`curl -s ifconfig.me`
2. 添加到微信公众号后台白名单
3. 如果 IP 不固定，使用 CIDR 范围

### 问题 3：标题/作者超长

**症状**：`errcode: 45003, title size out of limit`

**限制**：
- 标题：64 字节（UTF-8）
- 作者：8 字节
- 摘要：120 字节

**解决**：
```python
# 检查字节数
len("标题".encode('utf-8'))  # 6 字节
```

### 问题 4：CSS 样式不生效

**症状**：表格、渐变等样式不显示

**原因**：微信编辑器不支持现代 CSS

**解决**：
- 使用内联样式
- 避免 flexbox、gradient
- 使用简单的表格和文字样式

### 问题 5：搜索 API 不可用

**症状**：无法搜索文章

**解决**：
1. 检查 Tavily API Key 是否正确
2. 检查网络连接
3. 检查免费额度是否用完

## 最佳实践

### 内容创作

1. **选题要新** — 关注最新热点和趋势
2. **标题要短** — 控制在 20 字以内
3. **摘要要精** — 突出核心价值
4. **内容要深** — 有数据、有观点、有温度
5. **配图要美** — 封面图清晰、专业

### 发布策略

1. **发布时间** — 工作日 8-10 点、18-20 点
2. **发布频率** — 每周 2-3 篇
3. **内容规划** — 提前规划选题
4. **互动管理** — 及时回复评论

### 数据优化

1. **标题优化** — A/B 测试不同标题
2. **摘要优化** — 突出价值点
3. **配图优化** — 测试不同封面
4. **内容优化** — 根据数据调整风格

## 更新日志

### v1.0.0 (2026-06-02)
- 初始发布
- 支持微信公众号 API 全接口
- 集成 Tavily 搜索 API
- 自动生成封面图
- 多种内容风格支持
- 微信兼容的 HTML/CSS 样式
- IP 白名单自动重试
- 中文内容正确编码

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

- 作者：清溪
- 公众号：徽映清溪
- 邮箱：your-email@example.com
