# wechatpay-bill-utils

用于批量解压、整理微信支付导出账单加密压缩包的命令行小工具。

## 环境要求

- Python 3.10+
- [7-Zip](https://www.7-zip.org/)（`7z` / `7zz`）

## 使用方法

### 1. 批量尝试密码解压

将账单压缩包与密码本（每行一个解压密码）放在同一目录后执行：

```bash
python decrypt-py.py --dir "D:\path\to\bills" --passwords "D:\path\to\password.txt" --workers 8
```

### 2. 扁平化整理目录

将子目录中解压出的账单文件统一移动到根目录，并自动清理空子目录（同名文件会自动跳过以防覆盖）：

```bash
# 先预览
python move.py --dir "D:\path\to\bills" --dry-run

# 确认无误后执行
python move.py --dir "D:\path\to\bills"
```

### 3. 合并多个 CSV 账单文件

自动跳过微信账单顶部的导出说明行、识别 `交易时间` 表头并去重合并为 Excel 友好的 UTF-8-SIG CSV（支持 `--encoding` 指定输入编码，如 `gbk`）：

```bash
python merge_bills.py --dir "D:\path\to\bills" --output "D:\path\to\merged_bills.csv"
python merge_bills.py --dir "D:\path\to\bills" --output "D:\path\to\merged_bills.csv" --encoding gbk
```

## 运行单元测试

```bash
python -m unittest discover -s tests -v
```
