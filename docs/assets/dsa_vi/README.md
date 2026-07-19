# DSA Brand Assets

如意金股 / RuyiDailyStockAnalysis 品牌视觉资产。

## 设计方向

采用 **Direction B「趋势金梭」**：对角上升白线 + 峰点圆 + 金-青渐变圆角方底。
- 16 px 仍清晰可辨
- 兼顾「如意」提势抽象隐喻与金融走势
- AI 量化感来自现代渐变与极简几何

## 文件清单

| 文件 | 说明 |
|------|------|
| `icon.svg` | 应用图标源文件 |
| `icon-{size}.png` | 16/32/48/64/128/180/256/512 px 位图 |
| `logo-light.svg` | 浅色主题 Logo |
| `logo-dark.svg` | 深色主题 Logo |
| `favicon.svg` | 网页 favicon SVG |
| `favicon.ico` | 网页 favicon ICO（含 16×16、32×32、48×48） |

## 使用方式

- **Web 副本**：`apps/dsa-web/public/brand/`
- **前端组件**：`apps/dsa-web/src/components/brand/BrandMark.tsx`
- **Favicon**：`apps/dsa-web/public/favicon.svg` / `favicon.ico`

## 生成脚本

```bash
python generate_brand.py
```

生成 PNG 与 favicon.ico。依赖 Pillow。
