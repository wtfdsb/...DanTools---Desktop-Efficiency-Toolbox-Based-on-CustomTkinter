# 蛋神工具箱

一个基于 CustomTkinter 的桌面效率工具箱，包含待办事项、话术粘贴、扫蛋、贪吃蛋和赞赏支持等功能。

## 功能

- 待办事项管理：新增、编辑、完成、删除、提醒与完成率统计
- 已办列表与工作日志：完成事项会记录到本地日志
- 话术粘贴：单击话术即可复制到剪贴板
- 扫蛋小游戏
- 贪吃蛋小游戏
- 赞赏弹窗：展示微信支付和支付宝收款码

## 运行

```powershell
python todo_app_new.pyw
```

## 打包

```powershell
python -m PyInstaller --clean --noconfirm --onefile --windowed --name 蛋神工具箱 --add-data ".\assets;assets" .\todo_app_new.pyw
```

打包后的 exe 会生成在 `dist` 目录中。
