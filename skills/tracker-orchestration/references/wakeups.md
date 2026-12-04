## 6. 唤醒怎么挂

| 场景 | 挂在哪 | 要点 |
|---|---|---|
| 依赖结束就开工 | 不挂唤醒，用关系 | 后置子任务建成 todo + 预填负责人 + `--blocked-by <前置>`；取消前置前，不想让后置开跑就先 `--remove-blocked-by` |
| 阶段完成 | 父 issue | `--until-children-done --stage <k> --expires-in 120h --on-timeout wake`；先查顶部是否已反映，没有才重建 |
| 全部完成 | 父 issue | `--until-children-done --expires-in 120h --on-timeout wake`；核对全部标准后发验收包或自验证据 |
| 兜底巡检（只大档） | 父 issue | `--kind every --every 4h --max-fires 30 --expires-in 120h`；查失败或卡住的运行、该跑没跑的子单、漏做的更新；没异常不评论；父单进 `in_review` / `done` 时停掉 |

## 7. 收件类子任务：收齐 N 份或超时才开工

平台没有「评论数达到 N」的条件，用定时轮询：
- 挂在父 issue：`--kind every --every 15m --max-fires <超时分钟÷15+1> --expires-in <超时+15m>`。
- 指令：数符合提交格式的评论（按来源去重）；不够且没超时就直接结束；收齐或超时就停掉本规则，把收件子任务指派给自己开工，超时的写明缺哪几份。
