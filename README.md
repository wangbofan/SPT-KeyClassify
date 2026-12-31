# KeyClassify · 钥匙按地图分类（SPT 5.0 移植版）

把**钥匙**和**钥匙卡**按所属地图归类：手册 / 跳蚤市场里的 `钥匙` 下面会多出 14 个统一的地图子分类，
钥匙名字前面自动加上 `【地图名】`，描述顶部可加一行地图标识，跳蚤市场的分类树也会同步跟着变。

> **适用版本：SPT 5.0.x（`SptVersion ~5.0.1`，即 5.0.1 – 5.0.x）**，按 SPT **5.0.1 / EFT 1.3.5.1** 的数据库与程序集编译、实测。
> SPT 4.1.x 请使用上游 1.0.2。

---

## 和 4.1 版最大的区别：SPT 5.0 的游戏手册自己带了地图子分类

EFT 1.3.5.1 起，游戏把 `机械钥匙`、`电子钥匙` 下面预先分好了各自的地图子分类，例如
`机械钥匙 → [!] 海关 / 工厂 / …`、`电子钥匙 → 实验室 / 破冰船 / …`，但：

- 它们仍然埋在 `机械钥匙` / `电子钥匙` 两层下面，机械钥匙和电子钥匙各有一套地图分类（同一个地图出现两次）；
- 子分类名字带 `[!]` 标记，且只覆盖了部分钥匙；
- 物品名本身没有任何地图信息。

本 mod 的移植思路保持不变：**把所有钥匙 / 钥匙卡拍平，统一挂到 `钥匙` 下面的一组地图分类里**，并把游戏自带的
那些旧分类在搬空后删掉。同时补上了 5.0 新增的 `航站（Terminal）`、`破冰船（Icebreaker）` 两张地图。

## 效果（SPT 5.0.1 / EFT 1.3.5.1，共 253 把手册钥匙）

```
手册 / 跳蚤市场
└─ 钥匙
   ├─ 海关        (36 把)
   ├─ 工厂        (4 把)
   ├─ 森林        (6 把)
   ├─ 立交桥      (17 把)
   ├─ 海岸线      (48 把)
   ├─ 储备站      (32 把)
   ├─ 实验室      (13 把)
   ├─ 灯塔        (18 把)
   ├─ 塔科夫街区  (49 把)
   ├─ 中心区      (4 把)
   ├─ 迷宫        (10 把)
   ├─ 航站        (4 把)   ← 5.0 新增地图
   ├─ 破冰船      (4 把)   ← 5.0 新增地图
   └─ 未知        (8 把，即游戏也没归到任何地图的钥匙)
```

物品名变成 `【海关】公司主管办公室钥匙`。描述默认保持原样——名字前缀已经带地图了，
想在描述顶部再加一行地图标识，把 `addDescriptionHeader` 设成 `true` 就行（默认是纯粗体 `<b>{map}</b>`，不带颜色）。
本 mod 不使用任何颜色标记：物品名、描述、分类都不上色。
语言跟随客户端：中文客户端显示中文，俄语客户端显示俄语……共支持游戏自带的 20 种语言，
地图名直接取游戏自己的地图名翻译，不需要额外维护词条（`航站` 在游戏语言表里没有独立词条，已在 `keymaps.json` 的 `names` 里补齐）。

原来的 `机械钥匙` / `电子钥匙` 以及游戏自带的 19 个地图子分类在搬空后会自动删除（可关闭）。

## 分类数据怎么来的、核对过没有

`config/keymaps.json` 不是手写猜的，是从 SPT 5.0.1 的 `handbook.json` 直接生成的（生成脚本见仓库 `tools/generate_keymaps.py`）：

- 以游戏 5.0 自带的 `机械钥匙` / `电子钥匙` 下的地图子分类为底表，把它们合并成 13 张地图 + `未知`，正好覆盖
  当前手册 `钥匙` 分类子树里的全部 **253** 条物品（220 条机械钥匙 + 25 条电子钥匙卡 + 8 条游戏留在根分类的钥匙）。
- 8 条留在 `未知` 的钥匙（游戏自己也没归到任何地图）：`(off)Black Keycard`、`折叠车钥匙`、`钥匙 2`、`钥匙 3`、
  `钥匙 5`、`机械钥匙`、`手枪收纳箱钥匙`、`武器保险柜钥匙`。想调整归属，直接把它们挪进任意地图的 `keys` 数组即可。
- 和 4.1 版的 228 条旧数据相比：新增 27 把（含航站、破冰船、中心区/海关/森林/街区/实验室等新钥匙），
  移除了 2 把已不在 5.0 手册里的旧钥匙（Missam 叉车钥匙、Unity Credit 银行档案室钥匙），
  另外游戏 5.0 调整了几把旧钥匙的分组（折叠车钥匙 → 海关、VAZ 车钥匙 → 海关、泵站前/后门钥匙 → 工厂、机械钥匙 → 未知），本 mod 跟随游戏 5.0 自己的分组。
- 每张地图的 `ragfairLevelToTrade`（跳蚤市场等级锁）取该地图来源分类里的最高值：纯机械钥匙地图 25，含电子钥匙卡的地图 30；
  `未知` 取 30。这样不会让任何钥匙比原版更早解锁，可在 `keymaps.json` 里逐地图调整。

## 安装

1. 把 `KeyClassify` 整个文件夹放进 `<SPT目录>/user/mods/`（本机已装到 `E:\TKF\SPT_Runtime\user\mods\KeyClassify`）
2. 启动服务端，日志里出现这行就说明生效了：

```
模组：KeyClassify 版本2.0.1 (GUID: com.keyclassify.server | targets SPT: ~5.0.1) 作者：ODT 已加载
[KeyClassify] Classified 253 key(s) into 14 map categories (14 created, 0 refreshed, 253 re-parented, 21 emptied category/categories removed).
[KeyClassify] Dropped SPT's cached handbook lookup so the flea market rebuilds it with the map categories.
```

> 只改服务端数据，不需要装客户端插件；卸载的话删掉文件夹、重启服务端即可。
> 已经装过的旧存档不受影响，键位、跳蚤价格、任务条件都不变，变的只是"手册里挂在哪个分类下"和显示名。

## 配置

### config/config.json

| 字段 | 默认值 | 说明 |
| --- | --- | --- |
| `enabled` | `true` | 总开关，关掉就完全不动手册 |
| `nameFormat` | `【{map}】{name}` | 物品名格式，`{map}` 本地化地图名，`{name}` 原名（必须有） |
| `addDescriptionHeader` | `false` | 是否在描述顶部插入地图标识（纯文字，不上色）。默认关 |
| `descriptionHeader` | `<b>{map}</b>` | 描述顶部那行的格式（只支持文本/粗体，不带颜色标记），仅 `addDescriptionHeader` 为 `true` 时生效 |
| `includeKeycards` | `true` | `false` 时钥匙卡保持原样，只有普通钥匙按地图分类（5.0 的钥匙卡在 `电子钥匙` 的子分类里，已按整棵子树识别） |
| `createUnknownCategory` | `true` | `false` 时不生成"未知"分类，这批钥匙留在原分类 |
| `removeEmptiedOriginalCategories` | `true` | 搬空后是否删掉原来的"机械钥匙 / 电子钥匙"及它们下面的游戏自建地图子分类 |
| `parentCategoryId` | `5b47574386f77428ca22b342` | 地图分类挂在哪里（默认是"钥匙"） |
| `mechanicalCategoryId` / `electronicCategoryId` | `5c518ec9…` / `5c518ed5…` | 原分类 id，用来判断钥匙卡、以及判断该不该删除 |

> 2.0.1 起已去掉颜色：原来的 `categoryColor` 配置项已删除（生成的分类 `Color` 固定为空字符串），
> `descriptionHeader` 默认改为不带 `<color=…>` 的 `<b>{map}</b>`。旧配置里如果还留着 `"categoryColor"`，读取时会直接忽略，不用手动删。

想让名字更朴素，把 `nameFormat` 改成 `[{map}] {name}` 之类的即可；改完重启服务端。

### config/keymaps.json

真正决定"哪把钥匙属于哪张地图"的地方。一个地图一个对象：

```json
{
  "id": "terminal",
  "categoryId": "6f646d000000000000000013",
  "order": "120140",
  "icon": "/files/handbook/6ae9af3d2d7d71f04b07a6aa.png",
  "localeKeys": ["Terminal"],
  "names": { "en": "Terminal", "ch": "航站", "jp": "ターミナル", "ru": "Терминал" },
  "ragfairLevelToTrade": 30,
  "keys": ["..."]
}
```

- `id`：内部标识，只出现在日志里；`unknown` 这个 id 受 `createUnknownCategory` 控制
- `categoryId`：手册分类 id，**必须是 24 位十六进制**，一旦有人玩过存档就别再改（它就是这个分类的身份证）
- `order`：排序，字符串；5.0 的 `钥匙` 顶级分类 order 是 `120`，游戏自带子分类是 `120010`/`120020`，本 mod 从 `120030` 排到 `120160`
- `icon`：分类图标，5.0 图标换成了哈希文件名，生成数据里直接使用游戏每张地图自己的图标；留空回退到机械钥匙图标 `/files/handbook/6ae9bf155eda0052a103ddf6.png`
- `localeKeys`：去游戏语言表里查地图名的键，按顺序取第一个命中的
- `names`：按语言硬覆盖地图名（优先级最高），不写也行；`未知` 与 `航站` 用到了它
- `ragfairLevelToTrade`：分类的跳蚤市场等级锁，可空（0 = 不锁）
- `keys`：属于这张地图的物品 tpl 列表

**加新钥匙 / 改归属**：把 tpl 从一张地图的 `keys` 数组挪到另一张即可；游戏更新加了新钥匙，重新跑一遍
`python tools/generate_keymaps.py --output src/SPT-KeyClassify/config/keymaps.json` 就行，不用改代码。
**加新地图**（新 DLC 图等）：复制一个对象，换 `id`、新的 `categoryId`（自己编 24 位十六进制，别重复）、`localeKeys` 写新图在语言表里的名字键。

## 原理（SPT 5.0 版）

- SPT 5.0 的手册数据是 `TemplateTable.Handbook`（`HandbookBase`：`Categories` + `Items`），本 mod 在
  `OnLoadOrder.PostLoad + 50` 执行，也就是**最后**改手册：读完配置后建地图分类 → 把物品的 `ParentId` 指到地图分类 →
  自底向上删掉搬空的原分类（`机械钥匙`/`电子钥匙` 及其所有空子树）。
- 跳蚤市场不需要另外处理：客户端跳蚤分类树就是手册树；服务端 `RagfairHelper.GetCategoryList` 也是按
  手册分类 id 找物品（`TemplatesWithParent` / `ChildrenCategories`），所以手册里分了组，跳蚤里自然就分开了。
- 名字和描述走语言表：给每种语言的 `LazyLoad<GlobalLocaleDictionary>` 挂一个 transformer，
  在该语言第一次被请求时改写 `"<tpl> Name"` / `"<tpl> Description"`，并写入分类名 `"<categoryId>"`。
- **跳蚤缓存（5.0 新增点）**：SPT 5.0 仍会把手册复制成 `HandbookHelper._handbookPriceCache`，还新增了
  `RagfairLevelService` 的 `_categories` / `_itemCategories` 缓存（按分类等级锁人）。启动时别的模块已经先读过手册价格，
  所以本 mod 改完手册后会同时把这两处缓存反射置空（`HandbookCacheRefresher`），下次访问自动按新手册重建。
- **分类等级锁**：5.0 的 `HandbookCategory` 新增 `RagfairLevelToTrade`，游戏原版机械钥匙锁 25 级、电子钥匙锁 30 级；
  本 mod 把生成分类的该字段设成对应地图的 `ragfairLevelToTrade`，避免搬分类后钥匙提前解锁。
- `PostLoad + 50` 排在 ItemInfo 之类会改名字的 mod 之后，因此它们加的稀有度染色、`★` 之类会留在内层，
  我们的 `【地图】` 前缀在最外层。

## 从源码构建

需要 .NET 10 SDK。SPT 5.0 的包尚未正式发布到 NuGet，所以改为直接引用本机 5.0.x 服务端目录里的程序集
（`SPTarkov.Server.Core` / `SPTarkov.Common` / `SPTarkov.DI` / `SPTarkov.Reflection` / `SemanticVersioning`）：

```
dotnet build -c Release                                   # 产物在 artifacts/ 下，并复制到 <SptServerDir>/user/mods/KeyClassify
dotnet build -c Release -p:SptServerDir="E:\TKF\SPT_Runtime"   # 指定服务端目录（默认值也是 E:\TKF\SPT_Runtime）
dotnet build -c Release -p:SkipModCopy=true               # 只编译，不碰游戏目录
```

> 程序集引用里记录的是编译时的服务端版本（`SPTarkov.Server.Core, Version=5.0.1.0`）。.NET 只会把引用向前滚动到更新的
> 5.0.x 服务端，所以用 5.0.1 编出来的 dll 可以在 5.0.1 及以后的 5.0.x 上加载；要对 5.0.0 发布的话把 `SptServerDir` 指过去重编并放宽 `SptVersion`。

## 更新日志

### 2.0.1

- 去掉颜色：`descriptionHeader` 默认改为 `<b>{map}</b>`（不再带 `<color=#00cccc>`），移除 `categoryColor` 配置项，生成/刷新分类时 `Color` 固定为空字符串；旧配置残留的 `categoryColor` 自动忽略。

### 2.0.0（SPT 5.0 移植）

- 适配 SPT 5.0.1 / EFT 1.3.5.1：重新生成 `keymaps.json`（253 把钥匙、13 张地图 + 未知，新增 `航站`、`破冰船`，地图图标改用 5.0 的分类图标）。
- 适配游戏 5.0 自带的地图子分类：`includeKeycards` 改为按 `电子钥匙` 整棵子树判断；搬空清理会自底向上删除 19 个游戏自建子分类 + 机械/电子两个根分类。
- 支持 5.0 的 `HandbookCategory.RagfairLevelToTrade`（逐地图配置，默认沿用原版 25/30 级锁），并同步清理 `RagfairLevelService` 的手册缓存。
- 地图分类 order 改为 5.0 的 `120030`–`120160`；`未知` / `航站` 名称补齐 20 种语言。
- 版本门控 `SptVersion` 改为 `~5.0.1`，改为引用本机 SPT 5.0.x 服务端程序集编译。
- 新增 `tools/generate_keymaps.py`，游戏更新后可从 `handbook.json` 一键重生成归属表。

### 1.0.2（SPT 4.1.x）

- `addDescriptionHeader` 默认改为 `false`：只在物品名前加 `【地图】`，不再往描述顶部插那行带颜色的地图标识。

### 1.0.1

- 修复在 SPT 4.1.5 上加载失败；改为按 NuGet 上 SPT 4.1.0 的程序集编译。

### 1.0.0

- 首个版本：钥匙 / 钥匙卡按地图分成 12 个子分类，名字加 `【地图】` 前缀，跳蚤市场分类树同步。

## 常见问题

- **名字/分类没变？** 确认服务端日志有 `[KeyClassify]` 那行；没有就是 mod 没加载（看 `user/logs/`）。
  客户端如果开着，重启客户端重新拉手册。
- **和别的 mod 冲突？** 本 mod 只改手册的 `ParentId`、语言表的名字/描述；如果另一个 mod 也搬钥匙，
  后加载的赢。把本 mod 的 `PostLoad + 50` 调大/调小（`Plugin.cs`）可以改变先后。
- **想恢复原样？** 把 `enabled` 设成 `false`（或删掉 mod），重启服务端。手册是每次启动从
  `SPT_Data/database/templates/handbook.json` 重新读的，不会留下永久修改。
- **跳蚤里地图分类是空的 / 等级锁不对？** 看日志有没有 `Dropped SPT's cached handbook lookup` 或
  `Dropped SPT's cached flea level lookup`；如果提示 `SPT changed how ...` 说明 SPT 又改了内部字段名，
  对应改 `HandbookCacheRefresher.cs` 里的字段名即可。
- **钥匙卡想单独放？** `includeKeycards: false`，钥匙卡会留在"电子钥匙"分类及其子分类里，只有机械钥匙被重新分类。
- **不想看到"未知"分类？** `createUnknownCategory: false`，这 8 把钥匙会留在 `机械钥匙` / `电子钥匙` 根分类下。
- **5.0 原版分类名字里的 `[!]` 哪去了？** 那是游戏自带子分类的名字；本 mod 把那些子分类删掉并换成了自己的地图分类（使用纯地图名）。
