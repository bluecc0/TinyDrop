# TinyDrop

> 极简轻量级图片压缩工具 - 基于 TinyPNG API

![TinyDrop](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

<div align="center">

![Icon](icon.png)

**拖拽即压缩，简单高效**

[功能特性](#功能特性) · [使用说明](#使用说明) · [API配置](#api配置) · [常见问题](#常见问题)

</div>

---

## 功能特性

- **极简操作** - 拖拽图片即可压缩，无需复杂设置
- **双模式支持**
  - **副本模式**：生成 `原文件名_min.扩展名`，保留原图
  - **覆盖模式**：直接替换原图，原图移入回收站
- **多格式支持** - JPG、JPEG、PNG、WebP
- **批量处理** - 支持拖拽单个文件或整个文件夹
- **额度显示** - 实时显示本月 API 使用次数
- **自动关闭** - 压缩完成后自动关闭窗口
- **精致界面** - 现代化深色主题，圆角设计

## 使用说明

### 三种拖拽方式

1. **拖拽到窗口**
   - 运行程序后，将图片拖到窗口上即可压缩
   - 按住 `Ctrl` 键拖拽 = 覆盖模式
   - 直接拖拽 = 副本模式

2. **拖拽到 exe**
   - 直接将图片拖到 `TinyDrop.exe` 上
   - 会弹出对话框选择处理模式

3. **拖拽到快捷方式**
   - 将图片拖到桌面快捷方式上
   - 创建覆盖模式快捷方式：运行 `创建覆盖模式快捷方式.bat`

### 处理模式

| 模式 | 操作方式 | 输出 |
|------|---------|------|
| 副本模式 | 直接拖拽 | `image.jpg` → `image_min.jpg` |
| 覆盖模式 | 按住 Ctrl 拖拽 | 原图移入回收站，替换为新文件 |

### 支持格式

- `.jpg` / `.jpeg`
- `.png`
- `.webp`

## 下载

### 方式一：直接下载（推荐）

从 [Releases](https://github.com/你的用户名/TinyDrop/releases) 页面下载最新的 `TinyDrop.exe`

### 方式二：自己打包

```bash
# 克隆仓库
git clone https://github.com/你的用户名/TinyDrop.git
cd TinyDrop

# 安装依赖
pip install -r requirements.txt

# 打包
pyinstaller TinyDrop.spec
```

## 安装

### Windows 用户

1. 下载 `TinyDrop.exe`
2. 将 `icon.ico` 放在同一目录（可选，用于显示图标）
3. 双击运行，或拖拽文件到 exe 上
4. 可选：创建桌面快捷方式方便使用

### 从源码运行

```bash
# 安装依赖
pip install -r requirements.txt

# 运行
python main.py
```

## API配置

TinyDrop 使用 TinyPNG API 进行图片压缩。免费账户每月可压缩 500 张图片。

### 内置 API Key

TinyDrop 已内置一个 API Key，可直接使用，无需额外配置。

> 免费账户每月 500 次额度，个人使用足够

### 使用自己的 API Key

1. 访问 [TinyPNG 官网](https://tinypng.com/developers) 注册账号
2. 获取 API Key
3. 编辑 `config.json`：

```json
{
    "api_key": "你的API密钥",
    "always_on_top": true
}
```

## 开发

### 项目结构

```
TinyDrop/
├── main.py                 # 程序入口
├── main_window.py          # 主窗口和 UI
├── config_manager.py       # 配置管理
├── tinypng_client.py       # TinyPNG API 客户端
├── config.json             # 配置文件
├── icon.png                # 图标源文件
├── icon.ico                # Windows 图标
├── TinyDrop.spec           # PyInstaller 配置
├── hook-tinify.py          # PyInstaller 钩子
├── requirements.txt        # Python 依赖
└── README.md               # 本文件
```

### 依赖

- **PyQt6** - GUI 框架
- **tinify** - TinyPNG API 客户端
- **send2trash** - 安全删除文件到回收站

### 本地开发

```bash
# 克隆仓库
git clone https://github.com/你的用户名/TinyDrop.git
cd TinyDrop

# 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 运行
python main.py
```

### 打包发布

```bash
# 生成图标
python generate_icon.py

# 打包
pyinstaller --clean TinyDrop.spec

# 输出在 dist/ 目录
```

## 常见问题

### 1. 压缩失败/网络错误

- 检查网络连接
- 确认 API Key 有效
- 检查本月额度是否用完

### 2. 图标不显示

- 确保 `icon.ico` 与 exe 在同一目录
- 将 exe 复制到其他位置（清除 Windows 图标缓存）
- 重启电脑

### 3. Ctrl+拖拽不生效

- 拖拽到 exe 时需要通过对话框选择模式
- 只有拖拽到运行中的窗口时 Ctrl 键才生效

### 4. 本月额度显示错误

- 首次使用需要完成一次压缩才能显示
- 额度数据来自 TinyPNG API

## 许可证

MIT License

## 致谢

- [TinyPNG](https://tinypng.com/) - 提供优秀的图片压缩 API
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - 强大的 Python GUI 框架
- [PyInstaller](https://www.pyinstaller.org/) - Python 打包工具

## 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

<div align="center">

**如果觉得有用，请给个 Star ⭐**

Made with ❤️

</div>
