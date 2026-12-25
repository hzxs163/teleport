# Teleport 汉化版

[Afnas-shan/teleport](https://github.com/Afnas-shan/teleport) 的中文汉化 fork。

## 下载

到 [Releases](../../releases) 页面下载最新的 `Teleport-v*-zh.apk`。

- 设备语言为中文时自动显示中文界面，其他语言显示英文
- 需要 Android 8.0+
- 使用前请在系统「开发者选项 → 模拟位置信息应用」中选择本应用

## 工作原理

本 fork 不直接修改上游 Java 源码，而是通过工具链自动完成汉化：

1. `localize.py` 扫描 `android/app/src/main/java` 中的用户可见字符串，
   生成 `values/strings.xml`（英文）与 `values-zh/strings.xml`（中文），
   并把 Java 源码中的硬编码字符串替换为 `getString(R.string.xxx)` 引用
2. 汉化产物在 CI 构建时现场生成，不提交到仓库，
   因此与上游代码不会产生合并冲突
3. 每日由 GitHub Actions（[sync-and-build.yml](.github/workflows/sync-and-build.yml)）自动：
   - 同步上游 `Afnas-shan/teleport` 的新提交到本 fork 的 `main`
   - 运行 `localize.py` 汉化
   - 构建 APK（固定 debug 密钥签名，可覆盖安装升级）
   - 发布 GitHub Release（tag 形如 `v3.1.1-zh-<上游提交短哈希>`）

## 本地构建

```bash
pip install Pillow
python localize.py
cd android && ./build-apk.sh   # 需要 JDK 17 + Android SDK 34
```
