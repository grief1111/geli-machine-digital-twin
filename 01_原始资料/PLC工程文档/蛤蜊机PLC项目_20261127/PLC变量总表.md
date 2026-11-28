# 蛤蜊机 PLC 变量总表（TIA V18 照建）

> 全部按文档里的符号名，**一字不差**照抄。建完编译，红线才会消失。
> 建块顺序：**① PLC 变量表 → ② DB_In → ③ DB_Out → ④ DB_Status → ⑤ DB_Param → ⑥ 写 FC**

---

## ① PLC 变量表（默认变量表）

路径：项目树 → `PLC_1 [CPU 1214C DC/DC/DC]` → **PLC 变量** → **默认变量表**

### 数字量输入（11 路）

| 名称 | 数据类型 | 地址 | 注释 |
|---|---|---|---|
| `I0.0_启动` | Bool | %I0.0 | 启动按钮，常开，按下=1 |
| `I0.1_停止` | Bool | %I0.1 | 停止按钮，常开，按下=1 |
| `I0.2_急停` | Bool | %I0.2 | 急停，**常闭**，1=正常 |
| `I0.3_水位低` | Bool | %I0.3 | 浮球，1=缺水 |
| `I0.4_水位高` | Bool | %I0.4 | 浮球（溢流口），1=溢水 |
| `I0.5_有料` | Bool | %I0.5 | 暂存箱有料检测 |
| `I0.6_推板前限位` | Bool | %I0.6 | 下料推板到位 |
| `I0.7_推板后限位` | Bool | %I0.7 | 推板回原位 |
| `I1.0_升降上限位` | Bool | %I1.0 | 承接底板在上 |
| `I1.1_升降下限位` | Bool | %I1.1 | 承接底板在下（浸入水浴） |
| `I1.2_安全门` | Bool | %I1.2 | **常闭**，1=门关好 |

### 数字量输出（11 路）

| 名称 | 数据类型 | 地址 | 注释 |
|---|---|---|---|
| `Q0.0_传送带1` | Bool | %Q0.0 | 接触器 KM1 |
| `Q0.1_传送带2` | Bool | %Q0.1 | 接触器 KM2 |
| `Q0.2_喷头` | Bool | %Q0.2 | 24V 电磁阀 |
| `Q0.3_毛刷正` | Bool | %Q0.3 | 接触器 KM3 |
| `Q0.4_毛刷反` | Bool | %Q0.4 | 接触器 KM4 |
| `Q0.5_进料正` | Bool | %Q0.5 | 接触器 KM5 |
| `Q0.6_进料反` | Bool | %Q0.6 | 接触器 KM6 |
| `Q0.7_离心机` | Bool | %Q0.7 | 接触器 KM7 |
| `Q1.0_升降上` | Bool | %Q1.0 | 接触器 KM8 |
| `Q1.1_升降下` | Bool | %Q1.1 | 接触器 KM9 |
| `Q4.0_加热棒` | Bool | %Q4.0 | SSR（接 SB 1222） |

### 模拟量输入

| 名称 | 数据类型 | 地址 | 注释 |
|---|---|---|---|
| `IW64_水温` | Int | %IW64 | PT100 经变送器 0~10V |

> **共 23 行**（11 DI + 11 DO + 1 AI）。

---

## ② DB_In（16 个变量）

路径：程序块 → 添加新块 → **数据块**，名称 `DB_In`，类型**全局 DB**

| # | 名称 | 数据类型 | 起始值 | 可从 HMI/OPC UA 访问 |
|---|---|---|---|---|
| 1 | `xStart` | Bool | false | ☑ |
| 2 | `xStop` | Bool | false | ☑ |
| 3 | `xEStop` | Bool | **true** | ☑ |
| 4 | `xWaterLow` | Bool | false | ☑ |
| 5 | `xWaterHigh` | Bool | false | ☑ |
| 6 | `xMaterial` | Bool | false | ☑ |
| 7 | `xPushFwdLim` | Bool | false | ☑ |
| 8 | `xPushBackLim` | Bool | false | ☑ |
| 9 | `xLiftUpLim` | Bool | false | ☑ |
| 10 | `xLiftDownLim` | Bool | false | ☑ |
| 11 | `xDoorClosed` | Bool | **true** | ☑ |
| 12 | `rWaterTemp` | Real | 25.0 | ☑ |
| 13 | `xSimMode` | Bool | false | ☑ |
| 14 | `xManBrushFwd` | Bool | false | ☑ |
| 15 | `xManBrushRev` | Bool | false | ☑ |
| 16 | `xManFeedRev` | Bool | false | ☑ |

> **xEStop 和 xDoorClosed 起始值必须是 `true`**（常闭逻辑）。设成 false，一上电就报急停。
> 若改起始值不生效，在 **OB100** 里补：`"DB_In"."xEStop" := TRUE;` `"DB_In"."xDoorClosed" := TRUE;`

---

## ③ DB_Out（11 个变量）

名称 `DB_Out`，类型**全局 DB**

| # | 名称 | 数据类型 | 起始值 | 对应端子 |
|---|---|---|---|---|
| 1 | `xConv1` | Bool | false | Q0.0 传送带1 |
| 2 | `xConv2` | Bool | false | Q0.1 传送带2 |
| 3 | `xSprayValve` | Bool | false | Q0.2 喷头 |
| 4 | `xBrushFwd` | Bool | false | Q0.3 毛刷正 |
| 5 | `xBrushRev` | Bool | false | Q0.4 毛刷反 |
| 6 | `xFeedFwd` | Bool | false | Q0.5 进料正 |
| 7 | `xFeedRev` | Bool | false | Q0.6 进料反 |
| 8 | `xCentrifuge` | Bool | false | Q0.7 离心机 |
| 9 | `xLiftUp` | Bool | false | Q1.0 升降上 |
| 10 | `xLiftDown` | Bool | false | Q1.1 升降下 |
| 11 | `xHeater` | Bool | false | Q4.0 加热棒 |

> 全部勾 **"可从 HMI/OPC UA 访问"**（NX 要读它）。

---

## ④ DB_Status（7 个变量）

名称 `DB_Status`，类型**全局 DB**，全部勾"可从 HMI/OPC UA 访问"

| # | 名称 | 数据类型 | 起始值 | 注释 |
|---|---|---|---|---|
| 1 | `xRunning` | Bool | false | 系统运行中 |
| 2 | `xAlarm` | Bool | false | 有报警 |
| 3 | `iStep` | Int | 0 | 当前工步：0待机/10进料/20清洗/30加热/40分离/90报警 |
| 4 | `sAlarmMsg` | String | '' | 报警文本（默认长度 String[254] 即可） |
| 5 | `rTempPV` | Real | 0.0 | 温度实测 ℃（UaExpert 看这个） |
| 6 | `rTempOut` | Real | 0.0 | 温度输出 0~100% |
| 7 | `diRunSeconds` | DInt | 0 | 累计运行秒数 |

---

## ⑤ DB_Param（10 个变量）

名称 `DB_Param`，类型**全局 DB**，全部勾"可从 HMI/OPC UA 访问"

| # | 名称 | 数据类型 | 起始值 | 注释 |
|---|---|---|---|---|
| 1 | `rTempSet` | Real | 90.0 | 开壳温度设定 ℃ |
| 2 | `rTempHyst` | Real | 5.0 | 温度回差 ℃（90 断、85 再开） |
| 3 | `rTempMax` | Real | 98.0 | 超温报警 ℃ |
| 4 | `tPushTimeout` | Time | T#5S | 推料动作超时 |
| 5 | `tLiftTimeout` | Time | T#8S | 升降动作超时 |
| 6 | `tHeatTimeout` | Time | T#15M | 加热到温超时 |
| 7 | `tClean` | Time | T#30S | 清洗节拍（调试改 T#3S） |
| 8 | `tHeat` | Time | T#120S | 保温节拍（调试改 T#5S） |
| 9 | `tSeparate` | Time | T#45S | 分离节拍（调试改 T#3S） |
| 10 | `rConvSpeed` | Real | 1.0 | 传送带速度系数（模型用） |

> **答辩演示前把 7/8/9 改成 3S / 5S / 3S**，不然一个循环要等 3 分半。

---

## 建表时的三个坑

| 坑 | 后果 | 规避 |
|---|---|---|
| 中文符号名全角/半角混用 | 编译报"未定义符号" | 下划线用半角 `_`，别用全角 `＿` |
| DB 忘了勾"可从 HMI/OPC UA 访问" | NX / UaExpert 看不到节点 | 建完逐个勾，然后**完全重建**编译 |
| 变量名大小写不一致 | 红线 | TIA 不区分大小写，但 OPC UA 节点名区分，统一按表里的写法 |

---

## 建完自检

1. **Ctrl+B 编译**，看"信息 → 编译"窗口有没有错误
2. 错误列表里每个"未定义符号"，对照本表补
3. 全部通过后，下载到 PLCSIM
4. UaExpert 连 `opc.tcp://192.168.0.1:4840`，能看到 `DB_In` / `DB_Out` / `DB_Status` / `DB_Param` 四个节点树，就对了
