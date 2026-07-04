# 螺纹钢基差跟踪工具

每天 11:30 和 15:00 自动采集上期所主力合约行情，写入飞书多维表格。

## 功能

- 📈 自动获取螺纹钢、热卷主力合约价格
- 📊 记录到飞书多维表格，公式自动计算基差和卷螺差
- 📱 手机/电脑随时填报现货价格
- 📉 飞书内置图表查看走势

## 目录结构

```
rebar-basis-tracker/
├── .github/workflows/
│   └── fetch-futures.yml   # GitHub Actions 定时任务
├── scripts/
│   ├── fetch_futures.py    # 期货行情抓取
│   ├── feishu_writer.py    # 飞书 API 写入
│   ├── config.py.example   # 配置模板
│   └── config.py           # 本地配置（不提交 git）
├── main.py                 # 主程序入口
├── requirements.txt        # Python 依赖
├── .gitignore
└── README.md
```

## 使用前准备

### 1. 创建飞书应用

1. 打开 [飞书开发者后台](https://open.feishu.cn/app)
2. 创建企业自建应用 → 开通「多维表格」权限
3. 获取 App ID 和 App Secret

### 2. 创建多维表格

在飞书新建多维表格，按以下字段创建：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 日期 | 日期 | YYYY-MM-DD |
| 时间点 | 文本 | "11:30" 或 "15:00" |
| 螺纹期货 | 数字 | 自动写入 |
| 热卷期货 | 数字 | 自动写入 |
| 🏙 重庆 — 永航 | 数字 | 手动填写 |
| 🏙 重庆 — 冶控 | 数字 | 手动填写 |
| 🏙 成都 — 成实 | 数字 | 手动填写 |
| 永航基差 | 公式 | = 永航 - 螺纹期货 |
| 冶控基差 | 公式 | = 冶控 - 螺纹期货 |
| 成实基差 | 公式 | = 成实 - 螺纹期货 |
| 卷螺差 | 公式 | = 热卷期货 - 螺纹期货 |
| 备注 | 文本 | 可选 |

从表格 URL 中提取 `APP_TOKEN` 和 `TABLE_ID`。

### 3. 本地使用

```bash
cd rebar-basis-tracker
pip install -r requirements.txt
cp scripts/config.py.example scripts/config.py
# 编辑 scripts/config.py 填入你的飞书凭据
python main.py
```

### 4. GitHub Actions 自动采集

1. 在 GitHub 创建仓库并推送代码
2. 仓库 Settings → Secrets and variables → Actions → 添加：

| Secret 名称 | 值 |
|------------|-----|
| `FEISHU_APP_ID` | 你的飞书 App ID |
| `FEISHU_APP_SECRET` | 你的飞书 App Secret |
| `FEISHU_APP_TOKEN` | 多维表格 APP_TOKEN |
| `FEISHU_TABLE_ID` | 多维表格 TABLE_ID |

3. 之后每天 11:25 和 14:55 自动采集并写入数据

## 手动填报

每天自动写入期货价格后，打开飞书多维表格：
1. 找到对应日期和时间点的行
2. 填入 🏙 重庆 — 永航、🏙 重庆 — 冶控、🏙 成都 — 成实 的现货价格
3. 基差和卷螺差自动计算

## 图表查看

在多维表格中创建图表视图，添加：
- 基差走势图（三条线：永航/冶控/成实）
- 卷螺差走势图
- 期货行情走势图
