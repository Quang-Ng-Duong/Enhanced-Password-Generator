# Enhanced Password Generator

<!-- cSpell:disable -->
<!-- spell-checker: disable -->
<!-- spellchecker: disable -->

Một ứng dụng tạo mật khẩu mạnh mẽ và an toàn với giao diện đồ họa và dòng lệnh.

## Tính năng chính

### 🔐 Tạo mật khẩu nâng cao

- **Mật khẩu ngẫu nhiên**: Tạo mật khẩu với độ dài từ 4-128 ký tự
- **Passphrase**: Tạo cụm từ mật khẩu dễ nhớ từ các từ ngẫu nhiên
- **Tùy chọn ký tự**: Chọn loại ký tự (chữ hoa, chữ thường, số, ký hiệu)
- **Ký tự duy nhất**: Đảm bảo không có ký tự nào lặp lại
- **Loại bỏ ký tự tương tự**: Tránh các ký tự dễ nhầm lẫn (il1Lo0O)
- **Loại bỏ ký tự mơ hồ**: Tránh các ký tự có thể gây vấn đề
- **Ký hiệu tùy chỉnh**: Sử dụng bộ ký hiệu riêng
- **Đảm bảo độ phức tạp**: Bắt buộc có ít nhất một ký tự từ mỗi loại được chọn

### 📊 Password Strength Analysis

- **Detailed Assessment**: Analyzes strength from "Very Weak" to "Very Strong"
- **Scoring System**: Point system from 0-10
- **Entropy**: Calculates password entropy (randomness)
- **Pattern Detection**: Identifies weak patterns like repeated characters, sequential numbers/letters
- **Gợi ý cải thiện**: Đưa ra các gợi ý để tăng độ mạnh

### 💾 Quản lý lịch sử

- **Lưu lịch sử**: Tùy chọn lưu lại các mật khẩu đã tạo
- **Xem lịch sử**: Hiển thị 50 mật khẩu gần nhất với thông tin chi tiết
- **Xuất lịch sử**: Xuất lịch sử ra file JSON hoặc TXT
- **Xóa lịch sử**: Xóa toàn bộ lịch sử khi cần

### ⚙️ Cài đặt linh hoạt

- **Cài đặt mặc định**: Lưu các tùy chọn mặc định
- **Tự động tải**: Tự động tải cài đặt khi khởi động
- **Tùy chỉnh giao diện**: Giao diện tab với nhiều tính năng

### 🖥️ Diverse Interface

- **Modern GUI**: Graphical interface with Tkinter
- **Command Line**: Full-featured command line interface
- **Auto Detection**: Automatically switches to CLI if GUI is not available

## How to Use

### Run the Application

```bash
python main.py
```

Choose interface:

- **1**: Graphical interface (GUI)
- **2**: Command line interface (CLI)

### Graphical Interface

#### Tab "Password Generator"

1. **Length Setting**: Choose password length (4-128)
2. **Select Character Types**: Check the character types you want to use
3. **Advanced Options**:
   - Unique Characters Only: No repeated characters
   - Exclude Similar: Remove similar-looking characters
   - Exclude Ambiguous: Remove ambiguous characters
   - Ensure Complexity: Ensure at least 1 character of each type
4. **Custom Symbols**: Enter custom symbol set (optional)
5. **Generate Password**:
   - Generate Password: Create 1 password
   - Generate 5 Passwords: Create 5 passwords at once
   - Generate Passphrase: Create password phrase

#### Tab "Settings"

- Configure default options
- Enable/disable history saving
- Save settings

#### Tab "History"

- View password generation history
- Export history to file
- Clear history

### Command Line Interface

Choose from menu:

1. **Generate single password**: Create 1 password
2. **Generate multiple passwords**: Create multiple passwords
3. **Generate passphrase**: Create password phrase
4. **View password history**: View history
5. **Settings**: Settings
6. **Exit**: Exit

## Security Features

- **Cryptographically secure**: Uses Python's `secrets` module
- **No password storage**: Only saves metadata, not actual passwords
- **Pattern analysis**: Detects and warns about weak patterns
- **High entropy**: Optimizes randomness

## Configuration Files

- `password_settings.json`: Stores user settings
- `password_history.json`: Stores password generation history (if enabled)

## System Requirements

- Python 3.6+
- Tkinter (usually included with Python)
- Standard modules: `secrets`, `random`, `string`, `json`, `os`, `datetime`, `re`

## Improvements from Previous Version

✅ **Tabbed interface** instead of single window
✅ **Advanced password analysis** with entropy and pattern detection
✅ **Passphrase generation** from random words
✅ **Password history** with file export capability
✅ **Flexible settings** with auto-save
✅ **Remove similar/ambiguous characters**
✅ **Custom symbols**
✅ **Ensure complexity**
✅ **Advanced CLI interface**
✅ **Strength progress bar**
✅ **File saving** and many other features

The application retains all previous functionality while adding many new features to become a professional and comprehensive password generation tool.
