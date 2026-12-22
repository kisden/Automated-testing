# 缺陷报告（BUG_REPORT）

- 被测系统：flaskServer 本地接口服务（`http://127.0.0.1:8787`）
- 测试类型：接口自动化测试
- 环境：Windows / Python 3.13.14 / pytest 7.4.4 / requests / Allure 2.30.0
- 测试时间：2026-12-22
- 关联自动化用例：`testcase/ProductManager/commitOrder_negative.yaml`、`testcase/Business interface/BusinessScenario.yml`

## 缺陷汇总

| 编号 | 标题 | 模块 / 接口 | 严重程度 | 优先级 | 状态 |
|---|---|---|---|---|---|
| BUG-001 | 提交订单接口未校验购买数量下限，传入负数仍下单成功 | 订单 / `/coupApply/cms/placeAnOrder` | 高 | P1 | 新建 |
| BUG-002 | 提交订单接口未校验库存/购买上限，999999 件仍下单成功 | 订单 / `/coupApply/cms/placeAnOrder` | 高 | P1 | 新建 |
| BUG-003 | 订单支付接口缺少订单状态校验，同一订单可重复支付 | 支付 / `/coupApply/cms/orderPay` | 高 | P0 | 新建 |

> BUG-001 与 BUG-002 同属「提交订单缺少购买数量合法性校验」，根因相同，修复时可合并处理，记录分开是为了对应两条自动化用例。

---

## BUG-001：提交订单接口未校验购买数量下限，传入负数仍下单成功

| 字段 | 内容 |
|---|---|
| 缺陷编号 | BUG-001 |
| 严重程度 | 高（影响订单金额与库存，属于资金/数据类缺陷） |
| 优先级 | P1（应在本迭代修复） |
| 所属模块 | 订单管理 / 提交订单 |
| 接口 | `POST /coupApply/cms/placeAnOrder` |
| 关联用例 | Allure：`下单失败·购买数量为负数`（`test_productList.TestLogin#test_commit_order_negative`） |
| 复现率 | 必现（3/3） |

**前置条件**

1. 被测服务已启动（`http://127.0.0.1:8787`）。
2. 商品列表可访问，能取到任意 `goodsId`（示例：`18382788819`）。

**复现步骤**

1. 调用 `GET /coupApply/cms/goodsList?msgType=getHandsetListOfCust&page=1&size=20`，记录任一 `goodsId`。
2. 调用 `POST /coupApply/cms/placeAnOrder`，请求头 `Content-Type: application/json;charset=UTF-8`，请求体如下：

```json
{
  "goods_id": "18382788819",
  "number": -1,
  "propertyChildIds": "2:9",
  "inviter_id": "127839112",
  "price": "128",
  "freight_insurance": "0.0",
  "discount_code": "002399",
  "consignee_info": {
    "name": "张三",
    "phone": 13800000000,
    "address": "北京市海淀区西三环北路74号院4栋3单元1008"
  }
}
```

3. 观察接口返回。

**预期结果**

- 接口拒绝请求，返回参数/业务错误码（例如 `error_code: 9001`，提示「参数错误或必填参数为空」或「购买数量不合法」）。
- 不生成订单，`orderNumber` 不应返回。

**实际结果**

- 接口返回成功并生成订单：

```json
{
  "crateTime": "2026-12-22 21:56:35",
  "error": "",
  "error_code": "0000",
  "message": "提交订单成功",
  "orderNumber": "351661172403183864744",
  "translate_language": "zh-CN",
  "userId": "3652682113285166717"
}
```

- 同参数在 `number: 0` 时返回 `{"error":"参数错误或必填参数为空","error_code":"9001"}`（用例「下单失败·购买数量为0」通过），说明服务端把 `0` 当作“参数为空”拦截，但没有对负数做范围校验。

**影响分析**

- 购买数量为负时，若下游按 `number × price` 计算金额，可能出现负金额订单、优惠倒挂或对账异常。
- 若后续接入库存扣减，负数会导致库存反向增加。

**修复建议**

- 服务端对 `number` 做类型与范围校验：必须是 ≥1 的整数，且不超过单次限购上限/库存。
- 校验失败返回统一错误码，不生成订单。

---

## BUG-002：提交订单接口未校验库存/购买上限，999999 件仍下单成功

| 字段 | 内容 |
|---|---|
| 缺陷编号 | BUG-002 |
| 严重程度 | 高（可绕过库存与限购，影响业务规则） |
| 优先级 | P1 |
| 所属模块 | 订单管理 / 提交订单 |
| 接口 | `POST /coupApply/cms/placeAnOrder` |
| 关联用例 | Allure：`下单失败·购买数量超出库存`（`test_productList.TestLogin#test_commit_order_negative`） |
| 复现率 | 必现（3/3） |

**前置条件**

1. 被测服务已启动。
2. 商品列表可访问，返回字段中包含 `goods_count`（示例商品 `18382788819` 的 `goods_count` 为 `233`）。

**复现步骤**

1. 调用 `GET /coupApply/cms/goodsList?msgType=getHandsetListOfCust&page=1&size=20`，取 `goodsId` 并记录其 `goods_count`。
2. 调用 `POST /coupApply/cms/placeAnOrder`，请求体与 BUG-001 相同，仅将 `number` 改为 `999999`（远大于 `goods_count`）。
3. 观察接口返回。

**预期结果**

- 接口拒绝请求，返回库存不足/超出限购类的业务错误码。
- 不生成订单。

**实际结果**

```json
{
  "crateTime": "2026-12-22 21:56:35",
  "error": "",
  "error_code": "0000",
  "message": "提交订单成功",
  "orderNumber": "556822649957398980058",
  "translate_language": "zh-CN",
  "userId": "3652682113285166717"
}
```

**影响分析**

- 购买数量超过库存/限购上限仍能成功下单，可能导致超卖，后续履约、退款、对账均会出错。

**修复建议**

- 下单前查询商品库存与限购规则，`number > min(库存, 限购上限)` 时拒绝并返回明确错误码。
- 与 BUG-001 同源，建议在参数校验层统一处理。

---

## BUG-003：订单支付接口缺少订单状态校验，同一订单可重复支付

| 字段 | 内容 |
|---|---|
| 缺陷编号 | BUG-003 |
| 严重程度 | 高（资金安全：重复扣款/重复支付） |
| 优先级 | P0（建议立即修复） |
| 所属模块 | 订单管理 / 订单支付 |
| 接口 | `POST /coupApply/cms/orderPay` |
| 关联用例 | Allure：`重复支付·同一订单再次支付应被拒绝`（`test_business_scenario.TestEBusinessScenario#test_business_scenario`） |
| 复现率 | 必现（3/3） |

**前置条件**

1. 被测服务已启动。
2. 已有一笔待支付订单：可通过 `POST /coupApply/cms/placeAnOrder` 正常下单（如 `number: 2`）获取 `orderNumber` 和 `userId`。

**复现步骤**

1. 正常提交订单，记录返回的 `orderNumber` 与 `userId`。
2. 第一次调用 `POST /coupApply/cms/orderPay`：

```json
{
  "orderNumber": "861518743676263251523",
  "userId": "3652682113285166717",
  "timeStamp": "1797947796"
}
```

   返回 `{"error_code":"0000","message":"订单支付成功"}`。

3. 使用**同一** `orderNumber` 和 `userId` 再次调用 `POST /coupApply/cms/orderPay`。
4. 观察第二次返回。

**预期结果**

- 第二次请求被拒绝，返回业务错误码（如「订单已支付，请勿重复支付」）。
- 订单状态仍为已支付，不产生第二次扣款/支付流水。

**实际结果**

```json
{
  "createTime": "2026-12-22 21:56:36",
  "error": "",
  "error_code": "0000",
  "message": "订单支付成功",
  "translate_language": "zh-CN"
}
```

- 第二次仍返回 `0000 订单支付成功`，接口未校验订单当前状态，也不具备幂等性。

**影响分析**

- 同一订单可被重复支付，若接入真实支付渠道会造成重复扣款和资金损失，对账数据不一致。
- 属于支付类接口最基本的状态机/幂等要求缺失。

**修复建议**

- 支付前校验订单状态，仅「待支付」状态允许支付；已支付/已关闭订单返回明确错误码。
- 更新订单状态时使用条件更新（CAS，`where orderNumber=? and status=待支付`）防止并发重复支付。
- 引入幂等键或对重复请求返回首次支付结果。

**备注（环境限制，非本缺陷）**

- 当前 flaskServer 只保留最近一笔订单：新订单生成后，旧订单支付会返回 `4000 订单编号或用户id不存在`。因此复现本缺陷时，两次支付之间不能插入新的下单请求；自动化用例中已把负向下单拆到独立文件并排在支付之后执行。

---

## 一键复现脚本

保存为 `repro.py`，在服务启动后执行 `python repro.py`，可一次性复现 3 个缺陷：

```python
import time
import requests

BASE = "http://127.0.0.1:8787"
s = requests.Session()

goods_id = s.get(
    BASE + "/coupApply/cms/goodsList",
    params={"msgType": "getHandsetListOfCust", "page": 1, "size": 20},
).json()["goodsList"][0]["goodsId"]


def place_order(number):
    payload = {
        "goods_id": goods_id,
        "number": number,
        "propertyChildIds": "2:9",
        "inviter_id": "127839112",
        "price": "128",
        "freight_insurance": "0.0",
        "discount_code": "002399",
        "consignee_info": {
            "name": "张三",
            "phone": 13800000000,
            "address": "北京市海淀区西三环北路74号院4栋3单元1008",
        },
    }
    return s.post(BASE + "/coupApply/cms/placeAnOrder", json=payload).json()


def pay(order_number, user_id):
    body = {"orderNumber": order_number, "userId": user_id, "timeStamp": int(time.time())}
    return s.post(BASE + "/coupApply/cms/orderPay", json=body).json()


# BUG-003：先正常下单，再连续支付两次（中间不要插入新的下单，否则旧订单失效）
order = place_order(2)
print("BUG-003 第1次支付:", pay(order["orderNumber"], order["userId"]))
print("BUG-003 第2次支付:", pay(order["orderNumber"], order["userId"]))

# BUG-001：负数数量下单
neg = place_order(-1)
print("BUG-001 number=-1:", neg)

# BUG-002：超库存数量下单
big = place_order(999999)
print("BUG-002 number=999999:", big)
```
