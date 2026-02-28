# Contributing to JSON Schema Enforcer Proxy

[English](#english) | [中文](#中文)

---

## English

Thank you for your interest in contributing to JSON Schema Enforcer Proxy!

### Project Status

This is currently a personal project maintained by [PerryLink](https://github.com/PerryLink). While contributions are welcome, please note that this project is primarily developed and maintained by a single developer.

### How to Report Issues

If you encounter any bugs or have feature requests:

1. Check the [existing issues](https://github.com/PerryLink/json-schema-enforcer-proxy/issues) to avoid duplicates
2. Create a new issue with a clear title and description
3. Include:
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Your environment (Python version, OS, etc.)
   - Relevant code snippets or error messages

### Development Environment Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/PerryLink/json-schema-enforcer-proxy.git
   cd json-schema-enforcer-proxy
   ```

2. **Install Poetry** (if not already installed)
   ```bash
   pip install poetry
   ```

3. **Install dependencies**
   ```bash
   poetry install
   ```

4. **Activate the virtual environment**
   ```bash
   poetry shell
   ```

5. **Run tests**
   ```bash
   pytest
   ```

### Code Standards

This project follows **PEP 8** style guidelines:

- Use 4 spaces for indentation
- Maximum line length: 88 characters (Black formatter default)
- Use meaningful variable and function names
- Add docstrings for public functions and classes
- Type hints are encouraged

**Formatting and Linting:**
```bash
# Format code with Black
black src/ tests/

# Lint with Ruff
ruff check src/ tests/

# Type checking with mypy
mypy src/
```

### Pull Request Process

1. **Fork the repository** and create a new branch
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the code standards

3. **Add tests** for new functionality

4. **Run the test suite** to ensure everything passes
   ```bash
   pytest
   ```

5. **Commit your changes** with clear commit messages
   ```bash
   git commit -m "Add feature: description of your changes"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request** with:
   - Clear description of changes
   - Reference to related issues (if any)
   - Screenshots or examples (if applicable)

### Questions?

Feel free to reach out:
- GitHub Issues: [Create an issue](https://github.com/PerryLink/json-schema-enforcer-proxy/issues)
- Email: novelnexusai@outlook.com

---

## 中文

感谢你对 JSON Schema Enforcer Proxy 项目的关注！

### 项目状态

这是一个由 [PerryLink](https://github.com/PerryLink) 个人维护的项目。虽然欢迎贡献，但请注意该项目主要由单个开发者开发和维护。

### 如何报告问题

如果你遇到任何 bug 或有功能建议：

1. 检查[现有 issues](https://github.com/PerryLink/json-schema-enforcer-proxy/issues) 避免重复
2. 创建新 issue，提供清晰的标题和描述
3. 包含以下信息：
   - 重现步骤（针对 bug）
   - 期望行为 vs 实际行为
   - 你的环境（Python 版本、操作系统等）
   - 相关代码片段或错误信息

### 开发环境搭建

1. **克隆仓库**
   ```bash
   git clone https://github.com/PerryLink/json-schema-enforcer-proxy.git
   cd json-schema-enforcer-proxy
   ```

2. **安装 Poetry**（如果尚未安装）
   ```bash
   pip install poetry
   ```

3. **安装依赖**
   ```bash
   poetry install
   ```

4. **激活虚拟环境**
   ```bash
   poetry shell
   ```

5. **运行测试**
   ```bash
   pytest
   ```

### 代码规范

本项目遵循 **PEP 8** 风格指南：

- 使用 4 个空格缩进
- 最大行长度：88 字符（Black 格式化器默认值）
- 使用有意义的变量和函数名
- 为公共函数和类添加文档字符串
- 鼓励使用类型提示

**格式化和检查：**
```bash
# 使用 Black 格式化代码
black src/ tests/

# 使用 Ruff 检查
ruff check src/ tests/

# 使用 mypy 类型检查
mypy src/
```

### Pull Request 流程

1. **Fork 仓库**并创建新分支
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **进行修改**，遵循代码规范

3. **为新功能添加测试**

4. **运行测试套件**确保全部通过
   ```bash
   pytest
   ```

5. **提交更改**，使用清晰的提交信息
   ```bash
   git commit -m "Add feature: 你的更改描述"
   ```

6. **推送到你的 fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **创建 Pull Request**，包含：
   - 清晰的更改描述
   - 相关 issue 引用（如有）
   - 截图或示例（如适用）

### 有问题？

欢迎联系：
- GitHub Issues: [创建 issue](https://github.com/PerryLink/json-schema-enforcer-proxy/issues)
- 邮箱: novelnexusai@outlook.com
