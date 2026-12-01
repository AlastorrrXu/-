# 汉语随笔

《人类图鉴》收录《一、留着小胡子的中年老师》和《二、蓝眼睛的金发阿姨》。两篇随笔的 Markdown 原稿保存在 [_source/manuscripts/renlei-tujian](_source/manuscripts/renlei-tujian/)。首页题图为根据第一篇创作的插画。

## 阅读与发布

本站位于本仓库的 `hanyu-suibi/` 子目录，随仓库现有的 GitHub Pages 站点发布。也可以下载后直接打开本目录的 `index.html` 离线阅读。

## 增加一篇随笔

1. 在 `hanyu-suibi/_source/manuscripts/renlei-tujian/` 中复制 `02.md` 为 `03.md`，保留系列名，替换篇名及正文。用空行分隔自然段。要开新系列，可以另建一个以小写英文和连字符命名的文件夹，从 `01.md` 写起。
2. 在仓库根目录运行 `python hanyu-suibi/_source/build.py`（Python 3.9 或更高版本，使用标准库）。
3. 提交 `hanyu-suibi/` 内的更新。目录和同系列的前后篇链接会一并生成。
