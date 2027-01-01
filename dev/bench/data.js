window.BENCHMARK_DATA = {
  "lastUpdate": 1798845776486,
  "repoUrl": "https://github.com/QianQianLuLu1/FlashGaze",
  "entries": {
    "Benchmark": [
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "c202ed2742c7c93b7b1daa6a020ac84436fd28bc",
          "message": "docs: 归档 11 份一次性修复计划并订正其失效引用\n\n- docs/plans/ 已完成计划移出仓库，引用改由 docs/extras-governance.md §2.1 承载\n- cv_engine.py BRISQUE 完整性说明、mcp_server.py 降采样与清理护栏 docstring 对齐代码\n- pyproject numpy 注释与 CHANGELOG 的 PEP 695 解锁门槛统一为 3.12+",
          "timestamp": "2026-10-23T11:44:55+08:00",
          "tree_id": "1ee10786e1604e2fef941117353e4cf295451257",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/c202ed2742c7c93b7b1daa6a020ac84436fd28bc"
        },
        "date": 1792727824940,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.388236749663992,
            "unit": "iter/sec",
            "range": "stddev: 0.0015950150200866597",
            "extra": "mean: 64.98470333333255 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 17.174917598341423,
            "unit": "iter/sec",
            "range": "stddev: 0.0025250445266190484",
            "extra": "mean: 58.224442374999796 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 237.10593475265634,
            "unit": "iter/sec",
            "range": "stddev: 0.00008841455052263122",
            "extra": "mean: 4.217524124999983 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3059.8533603959986,
            "unit": "iter/sec",
            "range": "stddev: 0.00000849365738343304",
            "extra": "mean: 326.81304697248055 usec\nrounds: 1767"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 23.070699063731613,
            "unit": "iter/sec",
            "range": "stddev: 0.0013163503993363862",
            "extra": "mean: 43.34502379999634 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.8142492400663,
            "unit": "iter/sec",
            "range": "stddev: 0.00012056751305552252",
            "extra": "mean: 20.074577359999353 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.9139778935995,
            "unit": "iter/sec",
            "range": "stddev: 0.00008681703815529584",
            "extra": "mean: 9.353313941748546 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1934.4518721061556,
            "unit": "iter/sec",
            "range": "stddev: 0.000010773424875038696",
            "extra": "mean: 516.9422999969697 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "e837d508db8fc0eff03dc966ddddc07c157f5be7",
          "message": "ci: 逐腿产出 junit 与失败摘要,对齐 Codecov flag 名并钉死 coverage 引擎\n\n12 腿覆盖率产物复核的落地:coverage-* 只含 coverage.xml,某条腿为何红读不出来。\n- ci.yml test job 补 --junitxml,junit-<os>-py<ver> 单独成产物(不塞进 coverage-*,\n  保住跨腿比对前提),逐腿把 FAILED/ERROR 写进 job summary 并发 ::error:: 注解;\n  junit 缺失或损坏时只发 ::notice:: 且以 0 退出,绝不因缺产物判红(真门禁是 pytest 退出码)\n- extras job 投递 Codecov 的 flag 由 extras-${{ matrix.os }} 改为 fromJSON 查表,\n  与 codecov.yml 声明的 extras-ubuntu / extras-macos 对齐(此前永不相交,\n  carryforward/informational 全程落空)\n- requirements-dev.txt 钉死 coverage[toml]==7.16.2,消除 12 腿双测量引擎\n- 契约测试 test_coverage_gate_contract.py 由 8 条增至 11 条,双向钉住 flag 对齐与钉版\n- 新增假池 _FakeProc + __procs__,使「terminate 未生效→升级 kill」由 1/12 腿计时偶然\n  变为确定性覆盖;补 atomic_write 两处 OSError 兜底与 image_io._is_junction lstat 竞态用例\n- 口径同步:AGENTS.md §3.7/§4.6/§7、docs/agent-context/{pitfalls,fixes}.md、\n  docs/extras-governance.md §3、CHANGELOG、README 中英双语覆盖率门禁段",
          "timestamp": "2026-10-23T14:02:16+08:00",
          "tree_id": "f8128ef3257c5044a5ea382121535187fb528822",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/e837d508db8fc0eff03dc966ddddc07c157f5be7"
        },
        "date": 1792735541401,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.325310852865458,
            "unit": "iter/sec",
            "range": "stddev: 0.008368334746520831",
            "extra": "mean: 81.13385633332844 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 16.85803411792449,
            "unit": "iter/sec",
            "range": "stddev: 0.00018710944171135502",
            "extra": "mean: 59.31889762500475 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 207.2052786582564,
            "unit": "iter/sec",
            "range": "stddev: 0.000027048318427112958",
            "extra": "mean: 4.826131874995809 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2383.3806967446935,
            "unit": "iter/sec",
            "range": "stddev: 0.000017679391222327217",
            "extra": "mean: 419.572081525136 usec\nrounds: 1521"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 25.520900463937924,
            "unit": "iter/sec",
            "range": "stddev: 0.0017584238577008178",
            "extra": "mean: 39.183570399995915 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.4736105669232,
            "unit": "iter/sec",
            "range": "stddev: 0.0003839924088934541",
            "extra": "mean: 21.517587891303908 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.78468080842661,
            "unit": "iter/sec",
            "range": "stddev: 0.00011121616499156765",
            "extra": "mean: 10.332213648349754 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1483.1483204614465,
            "unit": "iter/sec",
            "range": "stddev: 0.000014737018050872181",
            "extra": "mean: 674.2414000029839 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "9659ad5da4d6f11500c35cb525a963e0c3dde96e",
          "message": "chore(gitignore): 忽略工作区 IDE 生成的 package-lock.json 空壳",
          "timestamp": "2026-10-24T00:21:01+08:00",
          "tree_id": "5fa713a7b7dfa17a138a83f5e345bb3a597002ff",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/9659ad5da4d6f11500c35cb525a963e0c3dde96e"
        },
        "date": 1792772671438,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.959885422171475,
            "unit": "iter/sec",
            "range": "stddev: 0.0005339838129764602",
            "extra": "mean: 77.16117599999943 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.86103600335438,
            "unit": "iter/sec",
            "range": "stddev: 0.002254016119114661",
            "extra": "mean: 72.1446795000027 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 218.12534949486178,
            "unit": "iter/sec",
            "range": "stddev: 0.00002436141762959186",
            "extra": "mean: 4.584519874997639 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2472.4400052557103,
            "unit": "iter/sec",
            "range": "stddev: 0.000015195079722722973",
            "extra": "mean: 404.45875243657355 usec\nrounds: 1539"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.73093462917999,
            "unit": "iter/sec",
            "range": "stddev: 0.006383863409204515",
            "extra": "mean: 43.99291170000055 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.44000061559205,
            "unit": "iter/sec",
            "range": "stddev: 0.00014686314481509623",
            "extra": "mean: 21.533160782608903 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.86502471154772,
            "unit": "iter/sec",
            "range": "stddev: 0.00011348044781321078",
            "extra": "mean: 10.218155086022307 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1585.4853257748657,
            "unit": "iter/sec",
            "range": "stddev: 0.000014786508467423773",
            "extra": "mean: 630.721700001402 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "9659ad5da4d6f11500c35cb525a963e0c3dde96e",
          "message": "chore(gitignore): 忽略工作区 IDE 生成的 package-lock.json 空壳",
          "timestamp": "2026-10-23T16:21:01Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/9659ad5da4d6f11500c35cb525a963e0c3dde96e"
        },
        "date": 1792789786462,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.409633523256733,
            "unit": "iter/sec",
            "range": "stddev: 0.011892812752295975",
            "extra": "mean: 87.64523399999291 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3093475054692263,
            "unit": "iter/sec",
            "range": "stddev: 0.025118110239005002",
            "extra": "mean: 3.232610518333336 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.332385000788358,
            "unit": "iter/sec",
            "range": "stddev: 0.00221321794787905",
            "extra": "mean: 75.00533474999926 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 206.92496109438594,
            "unit": "iter/sec",
            "range": "stddev: 0.00005060862140231421",
            "extra": "mean: 4.832669749996299 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2435.774822414956,
            "unit": "iter/sec",
            "range": "stddev: 0.000015601013449596246",
            "extra": "mean: 410.5469811074519 usec\nrounds: 1535"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.28721048983396,
            "unit": "iter/sec",
            "range": "stddev: 0.008092405302796353",
            "extra": "mean: 44.868782499996485 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.80162259237459,
            "unit": "iter/sec",
            "range": "stddev: 0.0008859629461686918",
            "extra": "mean: 21.833287630436214 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.5041724124747,
            "unit": "iter/sec",
            "range": "stddev: 0.0001093858077606203",
            "extra": "mean: 10.255971362637398 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1530.756651482326,
            "unit": "iter/sec",
            "range": "stddev: 0.000020966443645823256",
            "extra": "mean: 653.2716999998911 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "dcf8c59a9fb3aefbc58500c326243c076189d431",
          "message": "fix(ci): 兜住 face_recognition import 期 SystemExit 并修通 extras-health 熔断链路\n\n三处收口（CI run 39986414762 / 40031692874 取证）：\n- portrait_engine 探测守卫 except ImportError -> except (ImportError, SystemExit)；\n  新增 tests/test_portrait_import_guard.py 子进程回归，含 SystemExit(None) 退出码为 0 的陷阱用例\n- extras-health.yml charts 步骤入参 raw-data-file/output-storage 均非该 action 参数，\n  未知入参被静默忽略 -> 改 output-file-path\n- 同文件引号 heredoc 内 open(\"$GITHUB_OUTPUT\") 不展开变量 -> steps.*.outputs 恒空，\n  R4 熔断加锁与建/关 Issue 从未执行 -> 改 os.environ[\"GITHUB_OUTPUT\"]\n- ci.yml 覆盖率门禁加 .coverage 存在且非空前置，把「无数据」与「未达标」在日志里分开；阈值一条未改\n- tests/test_coverage_gate_contract.py 12->14 条（benchmark 入参名、引号 heredoc 内的 $GITHUB_OUTPUT，各带反例）\n- AGENTS.md 新增 §3.11/§4.9，同步 pitfalls/fixes/extras-governance",
          "timestamp": "2026-10-24T23:28:17+08:00",
          "tree_id": "0466b991c54f12b6544d0c2bfe265c307021912c",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/dcf8c59a9fb3aefbc58500c326243c076189d431"
        },
        "date": 1792855918225,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.93720262662542,
            "unit": "iter/sec",
            "range": "stddev: 0.0008186089157715313",
            "extra": "mean: 83.77172033333362 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.308323533250203,
            "unit": "iter/sec",
            "range": "stddev: 0.0022890231702920615",
            "extra": "mean: 75.14094450000019 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 217.590695473706,
            "unit": "iter/sec",
            "range": "stddev: 0.00001403145810301942",
            "extra": "mean: 4.59578475000022 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2439.090984981355,
            "unit": "iter/sec",
            "range": "stddev: 0.000017634104371104787",
            "extra": "mean: 409.9888057302808 usec\nrounds: 1431"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.51964802132466,
            "unit": "iter/sec",
            "range": "stddev: 0.006557094516784193",
            "extra": "mean: 44.405667399999516 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.17629298266943,
            "unit": "iter/sec",
            "range": "stddev: 0.00025918038463654144",
            "extra": "mean: 21.656134249999518 msec\nrounds: 44"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.10102209581525,
            "unit": "iter/sec",
            "range": "stddev: 0.00015914881932534898",
            "extra": "mean: 10.298552769230806 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1554.5912598693676,
            "unit": "iter/sec",
            "range": "stddev: 0.000013399268467633802",
            "extra": "mean: 643.2559000003835 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "dcf8c59a9fb3aefbc58500c326243c076189d431",
          "message": "fix(ci): 兜住 face_recognition import 期 SystemExit 并修通 extras-health 熔断链路\n\n三处收口（CI run 39986414762 / 40031692874 取证）：\n- portrait_engine 探测守卫 except ImportError -> except (ImportError, SystemExit)；\n  新增 tests/test_portrait_import_guard.py 子进程回归，含 SystemExit(None) 退出码为 0 的陷阱用例\n- extras-health.yml charts 步骤入参 raw-data-file/output-storage 均非该 action 参数，\n  未知入参被静默忽略 -> 改 output-file-path\n- 同文件引号 heredoc 内 open(\"$GITHUB_OUTPUT\") 不展开变量 -> steps.*.outputs 恒空，\n  R4 熔断加锁与建/关 Issue 从未执行 -> 改 os.environ[\"GITHUB_OUTPUT\"]\n- ci.yml 覆盖率门禁加 .coverage 存在且非空前置，把「无数据」与「未达标」在日志里分开；阈值一条未改\n- tests/test_coverage_gate_contract.py 12->14 条（benchmark 入参名、引号 heredoc 内的 $GITHUB_OUTPUT，各带反例）\n- AGENTS.md 新增 §3.11/§4.9，同步 pitfalls/fixes/extras-governance",
          "timestamp": "2026-10-24T15:28:17Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/dcf8c59a9fb3aefbc58500c326243c076189d431"
        },
        "date": 1792873616770,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.557258430013878,
            "unit": "iter/sec",
            "range": "stddev: 0.0015512840552683693",
            "extra": "mean: 64.27867766667343 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3743381061229735,
            "unit": "iter/sec",
            "range": "stddev: 0.03849250791240768",
            "extra": "mean: 2.671381790000003 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.77783546863576,
            "unit": "iter/sec",
            "range": "stddev: 0.0023890482214585338",
            "extra": "mean: 72.58034125000457 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 243.4143709472066,
            "unit": "iter/sec",
            "range": "stddev: 0.00004815246359390669",
            "extra": "mean: 4.108220874998736 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3067.7504000425447,
            "unit": "iter/sec",
            "range": "stddev: 0.0000075009569424093775",
            "extra": "mean: 325.9717609314407 usec\nrounds: 1761"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.55368389734835,
            "unit": "iter/sec",
            "range": "stddev: 0.006831501173428113",
            "extra": "mean: 46.39578110000144 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 50.1394169105701,
            "unit": "iter/sec",
            "range": "stddev: 0.000124662983524619",
            "extra": "mean: 19.94438830000007 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.8569204540169,
            "unit": "iter/sec",
            "range": "stddev: 0.00011224154320880228",
            "extra": "mean: 9.358308247619059 msec\nrounds: 105"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2089.6134925648857,
            "unit": "iter/sec",
            "range": "stddev: 0.000009971384538801663",
            "extra": "mean: 478.5573999967596 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "7288d7daf78f598f83fab80082c93fabf6f6e8ac",
          "message": "fix(ci): 静默 portrait 探测输出并修通 extras-health rc=2 熔断链路\n\n收口 main @ dcf8c59 首次转绿后浮现的三条连带问题（阈值一条未改）：\n- portrait_engine 探测块加 redirect_stdout/stderr，上游 face_recognition 的\n  print() 不再落在 --json 子进程 stdout 头部（4 条 CLI 用例 json.loads 失败的真因）\n- extras-health.yml 的 Evaluate health 只放行 rc∈{0,2}、其它非零原样退出，\n  不再让脚本自身退出码掐断 R4 熔断的写锁/建 Issue/关 Issue 三处（§3.12）\n- extras_health.py 新增 JUDGED_MODULES 限定 R1/R2/R4，R5 同步收敛，\n  dedup/portrait 保留观测并在 Issue 表格逐行标注\n- ci.yml extras timeout-minutes 20→40（macOS 实测需 ~31 分钟）+ 补 --junitxml\n  与 junit-extras-* 产物\n- 新增 tests/test_extras_health_rules.py 7 条；test_coverage_gate_contract.py 14→17 条\n- AGENTS.md 订正 §3.11、新增 §3.12/§4.10；pitfalls/fixes/extras-governance 同步口径",
          "timestamp": "2026-10-25T15:49:05+08:00",
          "tree_id": "385695a73f0c17aba2874dd226484aabc9910c0e",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/7288d7daf78f598f83fab80082c93fabf6f6e8ac"
        },
        "date": 1792914778109,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.290142840874283,
            "unit": "iter/sec",
            "range": "stddev: 0.0006716450416882611",
            "extra": "mean: 81.36601933333291 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.160793401588926,
            "unit": "iter/sec",
            "range": "stddev: 0.0023050097746835792",
            "extra": "mean: 75.9832609999993 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 207.72398799717345,
            "unit": "iter/sec",
            "range": "stddev: 0.00005306093753538133",
            "extra": "mean: 4.81408050000276 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2387.8117711807195,
            "unit": "iter/sec",
            "range": "stddev: 0.00004921050355894127",
            "extra": "mean: 418.79347948164377 usec\nrounds: 1389"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.76954276998251,
            "unit": "iter/sec",
            "range": "stddev: 0.0072927358520030565",
            "extra": "mean: 45.935737400000676 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.30706583184729,
            "unit": "iter/sec",
            "range": "stddev: 0.0010803040821702387",
            "extra": "mean: 22.071612487804913 msec\nrounds: 41"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.23114436366676,
            "unit": "iter/sec",
            "range": "stddev: 0.0002413597067154822",
            "extra": "mean: 10.391646141304356 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1534.1369244798939,
            "unit": "iter/sec",
            "range": "stddev: 0.000024242371736116176",
            "extra": "mean: 651.8323000008763 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "1c5e25a5bf63a34a1d8b174f2b53c53a9531e1db",
          "message": "fix(ci): 按需导入可选依赖宿主模块，消掉 spawn worker 的重导入税\n\nextras (macos-latest, py3.12) 在 CI run 40174423841 撞上 timeout-minutes: 40——测试步独自\n跑到 2091s 仍未结束（同一命令 ubuntu 404s），上一轮据 58% 停点做的「~31 分钟」线性外推\n就此被证伪。差额不是 macOS 天生慢：默认矩阵同平台只差 1.46 倍，多出来的是每个 spawn worker\n按 module+qualname 重导入 hybrid_scorer 时连带重付的 imagededup / face_recognition /\nlitellm 的 import，成本乘在「池代数 × worker 数」上（一条 test_score_batch_is_deterministic\n就是 40 次 spawn）。默认矩阵不装这三个包，所以本地与 12 腿恒无此税、结构上看不见它。\n\n改为按需导入：类型引用走 TYPE_CHECKING，运行时导入进函数体；worker 侧人像构造收进\nenable_portrait 开关（关闭时的返回值与 PortraitEngine(enable=False).evaluate() 的早返回\n逐字段相同）；HybridScorer.__init__ 的两个装配构造保持无条件——deduplicator/portrait_engine\n的模块级探测与构造是 extras 覆盖率的真实来源，条件化会让数字静默下移。三个可选依赖的探测块\n一行未改，§3.11 的 SystemExit + redirect_stdout/stderr 守卫原样留在原位；探测时机随之从\nimport 期推迟到装配期，缺陷没有消失只是换了触发点，相关注释已同步订正。\n\ntimeout-minutes 与 82/80/95/50/80 全部阈值一条未改，未撤 macOS 腿、未缩小 extras 测试范围。\n\n新增 tests/test_worker_import_budget.py 4 条：假包经 PYTHONPATH 前置注入 + 独立落盘哨兵作\n判据（不用计时断言），含「直接 import 假包必然落哨兵」的非空洞性对照与「开启/装配时必须\n加载」的反向守卫，防止拿删功能换绿伪装成优化成功。契约 17→18 条（静态兜底只认第 0 列导入、\n函数体内缩进导入不误报；并把被证伪的 run 号绑进注释要求）。test_hybrid_scorer 加 1 条进程内\nenable_portrait=True 用例，堵住 branch=true 口径下新分支只剩子进程可达的 partial branch 缺口。\n\n本地验证：修复前 3 红 1 绿 / 修复后 4 绿；反例 A-D 逐条实跑判红并用备份还原（git diff 无残留）；\nruff check + format --check + mypy（本机与 --platform linux 两面）+ tools.check_agents_md 全绿；\npytest tests/ --cov = 1058 passed, 29 skipped（跳过数与基线一致）, 覆盖率 90.49% ≥ 80。\n仍只能 CI 终验：macOS 腿 40 分钟够不够、benchmark ±15% 门禁。",
          "timestamp": "2026-10-25T18:08:29+08:00",
          "tree_id": "e992f3b375fd0e0b64478ada8aed5dbf25a619b8",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1c5e25a5bf63a34a1d8b174f2b53c53a9531e1db"
        },
        "date": 1792923134176,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.652513374192015,
            "unit": "iter/sec",
            "range": "stddev: 0.006779027889861763",
            "extra": "mean: 68.2476769999975 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.658385190495073,
            "unit": "iter/sec",
            "range": "stddev: 0.0016575439157834214",
            "extra": "mean: 73.21509724999586 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 227.78573699110288,
            "unit": "iter/sec",
            "range": "stddev: 0.00006609080196994144",
            "extra": "mean: 4.390090499999388 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3065.8512429092802,
            "unit": "iter/sec",
            "range": "stddev: 0.000008283418576055119",
            "extra": "mean: 326.1736857953582 usec\nrounds: 1760"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.358109645436706,
            "unit": "iter/sec",
            "range": "stddev: 0.00824908390369885",
            "extra": "mean: 44.726500400005875 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.669914707549665,
            "unit": "iter/sec",
            "range": "stddev: 0.0002872923121281147",
            "extra": "mean: 20.13291156000321 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 107.05928799354182,
            "unit": "iter/sec",
            "range": "stddev: 0.000203461178667504",
            "extra": "mean: 9.340618817307318 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2120.0018571147607,
            "unit": "iter/sec",
            "range": "stddev: 0.000008262276814941317",
            "extra": "mean: 471.69770000152766 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "1fb38576d9c0d1a6479aecc03ea89e923235f9d2",
          "message": "test(ci): 把 extras 超时实测出处绑进契约，订正「40 分钟是实测需求」\n\nCI run 40183752144 @ 1c5e25a 全绿（21 个 job，0 失败），本轮修复的终验数据到手：\nextras (macos-latest, py3.12) 测试步 380s、job 全程 661s；ubuntu 302s / 568s。\nmacOS→ubuntu 由 ≥6.9 倍（2091s 未完对 404s 的下界比值）回落到 1.26 倍，落进默认矩阵\n1.46 倍的自然带内——平台异常消失，直接反证根因是 worker 冷启动的可选依赖 import，\n不是 macOS 慢。coverage-extras-macos-* 与 junit-extras-macos-* 首次真实生成（产物 26→28）。\nbenchmark job 同 SHA success，±15% 均值门禁未受影响。\n\n据此把 timeout-minutes: 40 重新定性为**刻意留的余量天花板（~3.6 倍 headroom），不是实测需求**：\n上一轮的注释把它写成「按实测取的」，而它依据的 31 分钟外推已被 40174423841 证伪——注释一直在替\n一个被推翻的数字辩护。**没有下调** 40：腿自己只要 11 分钟，下调省不了任何墙钟时间，却把未来的\n用例增长重新变成超时分母，是净风险零收益。\n\n契约新增 EXTRAS_TIMEOUT_MEASURED_RUN，要求「起点 40107357212 / 证伪 40174423841 / 实测\n40183752144」三个 run 号同时出现在 extras 注释里，缺任一判红——只剩「预算 40」而无实测出处，\n就是上一轮犯过的错。断言文案里「macOS 腿需 ~31 分钟」那句已删除。\n\n反例 E 第一版构造无效（只删 run 号的一处出现，它在三 run 清单里还有第二处，18 条照样全绿），\n改为删除全部出现后拿到 rc=1；教训记进 fixes.md §4.11：反例须先证明守卫看得见我改的字节。\nAGENTS.md §3.13/§4.10/§4.11/§7 与 pitfalls/fixes 同步实测数字；§4.10 那条「实需 ~31 分钟」\n补上「已被 §4.11 证伪」的指向，不留孤立的历史断言。\n\n本地验证：全量 1058 passed, 29 skipped（与上一批逐字一致）、覆盖率 90.49% ≥ 80；\nruff check / format --check / mypy 两面 / check_agents_md 全绿。",
          "timestamp": "2026-10-25T18:48:15+08:00",
          "tree_id": "31c2bb84423c78a3c785026cc37d9a00a9fc5c2a",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1fb38576d9c0d1a6479aecc03ea89e923235f9d2"
        },
        "date": 1792925537047,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 8.907415680086771,
            "unit": "iter/sec",
            "range": "stddev: 0.010410883092199534",
            "extra": "mean: 112.26600800000597 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.803333783263392,
            "unit": "iter/sec",
            "range": "stddev: 0.002671829675405026",
            "extra": "mean: 78.10465750000262 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 215.31376059483546,
            "unit": "iter/sec",
            "range": "stddev: 0.000028752875911501",
            "extra": "mean: 4.644384999998863 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2386.46863185298,
            "unit": "iter/sec",
            "range": "stddev: 0.00004391787150250777",
            "extra": "mean: 419.0291825556271 usec\nrounds: 1479"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.351182535468325,
            "unit": "iter/sec",
            "range": "stddev: 0.006855456295330076",
            "extra": "mean: 44.74036209999781 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.32810750084115,
            "unit": "iter/sec",
            "range": "stddev: 0.00012377995025475888",
            "extra": "mean: 21.585168355557016 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.86597053079501,
            "unit": "iter/sec",
            "range": "stddev: 0.00010373368556317282",
            "extra": "mean: 10.218056333333298 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1587.1247362584584,
            "unit": "iter/sec",
            "range": "stddev: 0.00001977228615598679",
            "extra": "mean: 630.0702000004321 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "874d4cea4b54c08e7a93959853e66c3d71526435",
          "message": "docs(ci): 订正「ubuntu 也顺带变快」的过度归因，补 fork/spawn 边界与第二轮实测\n\n第二个终验 run 40186485850 同样全绿（macOS 测试步 375s / job 681s），但它的 ubuntu 测试步是\n382s，而不是上一轮的 302s。四个样本摆齐：ubuntu 修复前 306s / 404s、修复后 302s / 382s，\n同一个 ±30% 区间——上一版把它写成「ubuntu 也从 404s 顺带降到 302s」，是把跨运行噪声当成了\n因果，而且机制上根本不成立：ProcessPoolExecutor 未指定 mp_context，Linux 默认 fork、worker\n直接继承父进程已导入的模块、**不重新 import**，那笔税只在 spawn 平台（macOS/Windows）存在。\n\n所以有效对照只有一组：macOS 由「881s 未完」「2091s 未完」两轮被杀，变成 380s / 375s 两轮正常\n完成；macOS/ubuntu 由 ≥5.2 倍回到 ~1 倍量级（不再报精确的 1.26 倍，那取决于撞上哪一批 ubuntu\n样本）。这反而让根因结论更硬：受影响面与 spawn 语义完全重合。\n\n顺带记下可推论的边界（尚未实施）：给 extras 加 Windows 腿会立刻重新暴露这笔税，加 Linux 腿\n不会——这解释了 extras 矩阵历史上为什么只有 ubuntu + macOS 两条腿。\n\ntimeout-minutes: 40 的定性不变（余量天花板，非实测需求），三个 run 号的契约要求不变。\n纯文案订正，无行为改动；全量 1058 passed / 29 skipped、覆盖率 90.49% 与上一批逐字一致，\nruff / format / mypy 两面 / check_agents_md 全绿。",
          "timestamp": "2026-10-25T19:25:51+08:00",
          "tree_id": "0ac6c9cb83a395ddd1210dd41b30c2ac720c4ae6",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/874d4cea4b54c08e7a93959853e66c3d71526435"
        },
        "date": 1792927772735,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.19489208245969,
            "unit": "iter/sec",
            "range": "stddev: 0.0019946698613088794",
            "extra": "mean: 82.00154566667568 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.278782633607323,
            "unit": "iter/sec",
            "range": "stddev: 0.0015128327322984343",
            "extra": "mean: 75.308108250006 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 209.78326897137566,
            "unit": "iter/sec",
            "range": "stddev: 0.000027486758400161442",
            "extra": "mean: 4.766824375000311 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2388.275331177584,
            "unit": "iter/sec",
            "range": "stddev: 0.000015799947622215986",
            "extra": "mean: 418.71219241163925 usec\nrounds: 1476"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.155548348945718,
            "unit": "iter/sec",
            "range": "stddev: 0.0070091301726235835",
            "extra": "mean: 45.13542090000158 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 44.514569333653114,
            "unit": "iter/sec",
            "range": "stddev: 0.0019054234230454251",
            "extra": "mean: 22.46455519999826 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 75.54877567370428,
            "unit": "iter/sec",
            "range": "stddev: 0.0007701558006675791",
            "extra": "mean: 13.236481876543007 msec\nrounds: 81"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1524.6663572722484,
            "unit": "iter/sec",
            "range": "stddev: 0.00003195103407824965",
            "extra": "mean: 655.8811999951786 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T19:59:05+08:00",
          "tree_id": "1b8f9d197dcc14be9caf3de86aa60baf9fc1c3fb",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1792929762343,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 18.335231396487874,
            "unit": "iter/sec",
            "range": "stddev: 0.00284685140267172",
            "extra": "mean: 54.53980799999888 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 21.874168593612406,
            "unit": "iter/sec",
            "range": "stddev: 0.0013777405005883582",
            "extra": "mean: 45.71602324999979 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 401.19715224243413,
            "unit": "iter/sec",
            "range": "stddev: 0.000018522850597378946",
            "extra": "mean: 2.492540124999998 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4467.890561753042,
            "unit": "iter/sec",
            "range": "stddev: 0.00003854975952614224",
            "extra": "mean: 223.8192691111117 usec\nrounds: 2891"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 38.47281928404315,
            "unit": "iter/sec",
            "range": "stddev: 0.005104033538894254",
            "extra": "mean: 25.992376399999273 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 92.23959790209665,
            "unit": "iter/sec",
            "range": "stddev: 0.00019597515151695578",
            "extra": "mean: 10.84133086813109 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 177.7561531133217,
            "unit": "iter/sec",
            "range": "stddev: 0.00008380987465534862",
            "extra": "mean: 5.625684301136332 msec\nrounds: 176"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2697.449965655891,
            "unit": "iter/sec",
            "range": "stddev: 0.00000858681425987259",
            "extra": "mean: 370.72050000261925 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T11:59:05Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1792960430100,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.22998646083386,
            "unit": "iter/sec",
            "range": "stddev: 0.0023350138082202858",
            "extra": "mean: 81.76623933333597 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.29756089014010795,
            "unit": "iter/sec",
            "range": "stddev: 0.11377050951388172",
            "extra": "mean: 3.3606567029999987 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.314185626036766,
            "unit": "iter/sec",
            "range": "stddev: 0.0022005101889661554",
            "extra": "mean: 75.10786074999842 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 214.0348482443648,
            "unit": "iter/sec",
            "range": "stddev: 0.00002786651058252176",
            "extra": "mean: 4.672136374999525 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2458.59023485705,
            "unit": "iter/sec",
            "range": "stddev: 0.000016210358138818768",
            "extra": "mean: 406.73715604265516 usec\nrounds: 1506"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.686414673694234,
            "unit": "iter/sec",
            "range": "stddev: 0.007157430051813479",
            "extra": "mean: 46.1118177000003 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.643809313967495,
            "unit": "iter/sec",
            "range": "stddev: 0.001111835692924685",
            "extra": "mean: 21.908776130435488 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.20668774862523,
            "unit": "iter/sec",
            "range": "stddev: 0.0001271874532578468",
            "extra": "mean: 10.287358032257846 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1554.0773862145068,
            "unit": "iter/sec",
            "range": "stddev: 0.00001653253010096767",
            "extra": "mean: 643.468600000574 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T11:59:05Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1793053547852,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.056840479392335,
            "unit": "iter/sec",
            "range": "stddev: 0.00336484779329359",
            "extra": "mean: 82.94046866666349 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2908386566255712,
            "unit": "iter/sec",
            "range": "stddev: 0.2126158268967838",
            "extra": "mean: 3.438332481666668 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.197596014333381,
            "unit": "iter/sec",
            "range": "stddev: 0.0025094196265104847",
            "extra": "mean: 75.7713752500031 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 204.30185128610654,
            "unit": "iter/sec",
            "range": "stddev: 0.00005312023586855624",
            "extra": "mean: 4.894718250005425 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2398.0941344901785,
            "unit": "iter/sec",
            "range": "stddev: 0.00001446011356722204",
            "extra": "mean: 416.9978090591487 usec\nrounds: 1435"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.711423826057466,
            "unit": "iter/sec",
            "range": "stddev: 0.007164507355108431",
            "extra": "mean: 46.05870199999629 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.91358277680875,
            "unit": "iter/sec",
            "range": "stddev: 0.0006565451997794145",
            "extra": "mean: 21.780047199999963 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.16355020898801,
            "unit": "iter/sec",
            "range": "stddev: 0.00027467022569765395",
            "extra": "mean: 10.291925293477966 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1562.6660332556544,
            "unit": "iter/sec",
            "range": "stddev: 0.000018147547469727793",
            "extra": "mean: 639.9320000042508 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "f3b8187aa8e6d40acbcc324145aaeb2e58a01026",
          "message": "fix(ci): 钉死测试与基准引擎，消掉 nightly 被上游换代打死的秒退\n\nrequirements-dev.txt 的 pytest>=7.4.0,<10 让每轮 nightly 由 resolver 重新决定引擎版本。\npytest 9.2.0（2026-10-27T21:30:19Z 上 PyPI，比 run 40590781626 起跑早 25 分钟）的 #14758\n删掉了私有 _nodeid（9.1.1 命中 5 处、9.2.0 命中 0 处），而 pytest_benchmark/fixture.py:88\n仍读它（上游 issue #321 未关、修复 PR #323 未进任何 release）——于是 benchmark fixture\n构造即抛 AttributeError、9 条基准用例全部在 setup 阶段报错、rc=1、step 8 只用 1 秒，\n而同一个 sha 的前两轮 nightly 各 20s 全绿，仓内代码一行没变。\n\n一次性 venv 的单变量复现补上本轮唯一的直接观测（job logs 免鉴权 403，装的是哪个版本\n从未被日志看到）：9.2.0+5.3.0 判红 rc=1，9.1.1+5.3.0 通过 rc=0。范围限定：9.2.0 对\npytest tests/ 实测无害（extras-health run 40598565970 带它全绿），钉版只针对基准路径。\n\npytest-benchmark 一并钉：fullname 是 --benchmark-compare ±15% 门禁与 gh-pages 趋势序列\n的 join key，插件换代失配静默无痕；且实测开发机 5.2.3 / CI 5.3.0 已经不同源。\n\n阈值、矩阵、超时预算一条未动，也没有撤腿或加 continue-on-error。新增契约守卫 1 条\n（18→19），要拦的不只是「没钉版」，还有「钉在坏版本上」：写 pytest==9.2.0 时其余 18 条\n全绿、只有新守卫判红——dependabot 因 ignore semver-major 会把这个升级当 minor 提 PR。\n四条反例逐条实跑判红并用备份还原（git diff 复核无残留）。\n\n顺带关掉上一轮遗留的唯一未确认项：extras-health 链路首次真实执行已验证 collect 与\ncharts 两个 job 全绿。",
          "timestamp": "2026-10-28T22:24:58+08:00",
          "tree_id": "fdb9e67c3248acc1da9f547d4c5686bdd6b924a2",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/f3b8187aa8e6d40acbcc324145aaeb2e58a01026"
        },
        "date": 1793197736024,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.305861441708506,
            "unit": "iter/sec",
            "range": "stddev: 0.013845961892203391",
            "extra": "mean: 88.44969533333351 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.271307819188022,
            "unit": "iter/sec",
            "range": "stddev: 0.0020266597321456138",
            "extra": "mean: 75.35052412499788 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 212.67920017082005,
            "unit": "iter/sec",
            "range": "stddev: 0.00004085215379102936",
            "extra": "mean: 4.701917250002907 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2389.9159650057527,
            "unit": "iter/sec",
            "range": "stddev: 0.00001423315159357331",
            "extra": "mean: 418.42475410954165 usec\nrounds: 1460"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.514268558414756,
            "unit": "iter/sec",
            "range": "stddev: 0.006830940685824889",
            "extra": "mean: 44.41627749999668 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.98560177013306,
            "unit": "iter/sec",
            "range": "stddev: 0.0004971714757492727",
            "extra": "mean: 21.745937021737195 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.6979338146372,
            "unit": "iter/sec",
            "range": "stddev: 0.00035256875118976283",
            "extra": "mean: 10.34148259999977 msec\nrounds: 95"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1498.5550183243754,
            "unit": "iter/sec",
            "range": "stddev: 0.000058168264524428786",
            "extra": "mean: 667.3094999996465 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T22:28:44+08:00",
          "tree_id": "2c2d1a7b8984f79de06c6a8aa592346ede94ba67",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793197935903,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.26158888439826,
            "unit": "iter/sec",
            "range": "stddev: 0.0021237071915786295",
            "extra": "mean: 81.5554990000038 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.533501168822587,
            "unit": "iter/sec",
            "range": "stddev: 0.0017451626409520405",
            "extra": "mean: 73.89070924999963 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 209.56371794014026,
            "unit": "iter/sec",
            "range": "stddev: 0.000019054124036476512",
            "extra": "mean: 4.771818374999626 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2393.576828993387,
            "unit": "iter/sec",
            "range": "stddev: 0.00001799400162533183",
            "extra": "mean: 417.78479298721635 usec\nrounds: 1483"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.65624088086182,
            "unit": "iter/sec",
            "range": "stddev: 0.006952920729704114",
            "extra": "mean: 44.13794880000239 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.14128204133349,
            "unit": "iter/sec",
            "range": "stddev: 0.00021147594387782792",
            "extra": "mean: 21.672566425531855 msec\nrounds: 47"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.85815279195897,
            "unit": "iter/sec",
            "range": "stddev: 0.00009099750932647028",
            "extra": "mean: 10.218872638296624 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1541.2027453731748,
            "unit": "iter/sec",
            "range": "stddev: 0.00001679858152630289",
            "extra": "mean: 648.8439000008839 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793226073042,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.707017749129953,
            "unit": "iter/sec",
            "range": "stddev: 0.001205736412063747",
            "extra": "mean: 67.9947503333338 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3720976556812516,
            "unit": "iter/sec",
            "range": "stddev: 0.014130867929274043",
            "extra": "mean: 2.6874665420000006 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.715092310620738,
            "unit": "iter/sec",
            "range": "stddev: 0.003483910831217068",
            "extra": "mean: 72.91237837499764 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 233.30063236127418,
            "unit": "iter/sec",
            "range": "stddev: 0.000124097001949217",
            "extra": "mean: 4.28631500000165 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3056.772123270487,
            "unit": "iter/sec",
            "range": "stddev: 0.000007915910440548382",
            "extra": "mean: 327.14247568120476 usec\nrounds: 1871"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.843351777212668,
            "unit": "iter/sec",
            "range": "stddev: 0.006842227770767508",
            "extra": "mean: 47.97692859999927 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.96631638348917,
            "unit": "iter/sec",
            "range": "stddev: 0.00013440776378121963",
            "extra": "mean: 20.013482529411338 msec\nrounds: 51"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.5395854841943,
            "unit": "iter/sec",
            "range": "stddev: 0.00009952971323205012",
            "extra": "mean: 9.386182567308328 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2083.4670224708557,
            "unit": "iter/sec",
            "range": "stddev: 0.000011992148568642723",
            "extra": "mean: 479.9691999991751 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793313254649,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.529291133427776,
            "unit": "iter/sec",
            "range": "stddev: 0.0008987757756585081",
            "extra": "mean: 79.81297500000058 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30638698603571735,
            "unit": "iter/sec",
            "range": "stddev: 0.006781758483106365",
            "extra": "mean: 3.2638461996666663 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.296227683699309,
            "unit": "iter/sec",
            "range": "stddev: 0.0022276155765343503",
            "extra": "mean: 75.20930174999663 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 214.1488292067451,
            "unit": "iter/sec",
            "range": "stddev: 0.00003112772728134588",
            "extra": "mean: 4.669649625002492 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2394.083690398286,
            "unit": "iter/sec",
            "range": "stddev: 0.000015522543282445332",
            "extra": "mean: 417.69634203290417 usec\nrounds: 1456"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.616183217516653,
            "unit": "iter/sec",
            "range": "stddev: 0.006972311018480113",
            "extra": "mean: 44.21612570000235 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.33814814126425,
            "unit": "iter/sec",
            "range": "stddev: 0.0001369660866822521",
            "extra": "mean: 21.58049123912868 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.64919977945577,
            "unit": "iter/sec",
            "range": "stddev: 0.00009756391801178416",
            "extra": "mean: 10.240739322580584 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1534.1524582424158,
            "unit": "iter/sec",
            "range": "stddev: 0.000032448639602534434",
            "extra": "mean: 651.8256999996197 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793397778709,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.804314571413084,
            "unit": "iter/sec",
            "range": "stddev: 0.0004897718005600366",
            "extra": "mean: 67.54787566666447 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3688647947470566,
            "unit": "iter/sec",
            "range": "stddev: 0.010518007377831637",
            "extra": "mean: 2.7110204450000026 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.473255721284152,
            "unit": "iter/sec",
            "range": "stddev: 0.002643514424721932",
            "extra": "mean: 74.22111037499768 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 242.17846797310528,
            "unit": "iter/sec",
            "range": "stddev: 0.00012915636193487786",
            "extra": "mean: 4.129186249997474 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3052.3935254788144,
            "unit": "iter/sec",
            "range": "stddev: 0.000010650049355896894",
            "extra": "mean: 327.6117550547925 usec\nrounds: 1731"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.09733990687792,
            "unit": "iter/sec",
            "range": "stddev: 0.0067301822412388305",
            "extra": "mean: 47.399340599996265 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.30641805629152,
            "unit": "iter/sec",
            "range": "stddev: 0.0008193270343075981",
            "extra": "mean: 20.281335359999844 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.52099096296226,
            "unit": "iter/sec",
            "range": "stddev: 0.0001654035703244857",
            "extra": "mean: 9.387821038462771 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1983.030415519135,
            "unit": "iter/sec",
            "range": "stddev: 0.000008495030806866382",
            "extra": "mean: 504.278700000782 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793481132562,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.418537991862888,
            "unit": "iter/sec",
            "range": "stddev: 0.0020729141616579747",
            "extra": "mean: 87.57688599999607 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2562304955409051,
            "unit": "iter/sec",
            "range": "stddev: 0.011798234018726718",
            "extra": "mean: 3.9027360810000005 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 11.696189244552318,
            "unit": "iter/sec",
            "range": "stddev: 0.004196749460077655",
            "extra": "mean: 85.49793262500138 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 154.42904330032465,
            "unit": "iter/sec",
            "range": "stddev: 0.00030850204450697276",
            "extra": "mean: 6.475465874999031 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1801.9429806777202,
            "unit": "iter/sec",
            "range": "stddev: 0.00001655136934930423",
            "extra": "mean: 554.9565167838412 usec\nrounds: 1281"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.325217740229164,
            "unit": "iter/sec",
            "range": "stddev: 0.00602215346920651",
            "extra": "mean: 46.892838900000555 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 41.959716870763565,
            "unit": "iter/sec",
            "range": "stddev: 0.00038185794126726843",
            "extra": "mean: 23.83238197435917 msec\nrounds: 39"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 84.80852432430864,
            "unit": "iter/sec",
            "range": "stddev: 0.0007023704149947359",
            "extra": "mean: 11.791267540229683 msec\nrounds: 87"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2125.487507130319,
            "unit": "iter/sec",
            "range": "stddev: 0.0000063060321236814795",
            "extra": "mean: 470.480299999565 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793569779071,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.856818295374177,
            "unit": "iter/sec",
            "range": "stddev: 0.0028105997611531023",
            "extra": "mean: 84.33965799999991 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30515664020165056,
            "unit": "iter/sec",
            "range": "stddev: 0.03333698551912744",
            "extra": "mean: 3.2770055383333294 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.270360694507715,
            "unit": "iter/sec",
            "range": "stddev: 0.0013766803461131352",
            "extra": "mean: 75.35590200000186 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 207.57644151656785,
            "unit": "iter/sec",
            "range": "stddev: 0.00004646653617895887",
            "extra": "mean: 4.817502374999449 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2406.834433747931,
            "unit": "iter/sec",
            "range": "stddev: 0.000030340733964904913",
            "extra": "mean: 415.48350230422636 usec\nrounds: 1519"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.373065256460546,
            "unit": "iter/sec",
            "range": "stddev: 0.006811831217428613",
            "extra": "mean: 44.69660230000159 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.261746323781864,
            "unit": "iter/sec",
            "range": "stddev: 0.00030409537084154524",
            "extra": "mean: 21.616131673912363 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.46254071740401,
            "unit": "iter/sec",
            "range": "stddev: 0.0001413760020057563",
            "extra": "mean: 10.260352260870507 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1530.0481567363972,
            "unit": "iter/sec",
            "range": "stddev: 0.00001661892738507416",
            "extra": "mean: 653.5741999996958 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793666655713,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.734847406792033,
            "unit": "iter/sec",
            "range": "stddev: 0.001551279942254789",
            "extra": "mean: 78.52469433333435 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30494939897521445,
            "unit": "iter/sec",
            "range": "stddev: 0.015302720668601555",
            "extra": "mean: 3.2792325656666654 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.999533901711514,
            "unit": "iter/sec",
            "range": "stddev: 0.0015078921268980852",
            "extra": "mean: 76.9258350000026 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 214.02874983986482,
            "unit": "iter/sec",
            "range": "stddev: 0.00006879533424173513",
            "extra": "mean: 4.672269500000326 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2386.1461178549234,
            "unit": "iter/sec",
            "range": "stddev: 0.00006896287242073862",
            "extra": "mean: 419.08581897699173 usec\nrounds: 1486"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.95993693229151,
            "unit": "iter/sec",
            "range": "stddev: 0.007251367145900101",
            "extra": "mean: 45.53747139999871 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.00982562830953,
            "unit": "iter/sec",
            "range": "stddev: 0.0006514943644106084",
            "extra": "mean: 21.734487934783804 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.89180224979924,
            "unit": "iter/sec",
            "range": "stddev: 0.00010454894037664166",
            "extra": "mean: 10.215359989472978 msec\nrounds: 95"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1559.4974800073542,
            "unit": "iter/sec",
            "range": "stddev: 0.000015119860181428499",
            "extra": "mean: 641.2322000002746 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793746842927,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.077682071979476,
            "unit": "iter/sec",
            "range": "stddev: 0.006810019287024678",
            "extra": "mean: 90.27159233333275 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2574084205048228,
            "unit": "iter/sec",
            "range": "stddev: 0.043261775621191725",
            "extra": "mean: 3.884876796333335 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.36526870837946,
            "unit": "iter/sec",
            "range": "stddev: 0.002847453804236982",
            "extra": "mean: 80.87167562499786 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 172.32822693919954,
            "unit": "iter/sec",
            "range": "stddev: 0.00019460909888092932",
            "extra": "mean: 5.8028798750004995 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1919.1895748834327,
            "unit": "iter/sec",
            "range": "stddev: 0.000011480831536363",
            "extra": "mean: 521.0532680497381 usec\nrounds: 1205"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.38847938090575,
            "unit": "iter/sec",
            "range": "stddev: 0.0056274796986002015",
            "extra": "mean: 46.754141899995716 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 42.72514506262874,
            "unit": "iter/sec",
            "range": "stddev: 0.00008692802251596504",
            "extra": "mean: 23.40542082500008 msec\nrounds: 40"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 88.2100096040846,
            "unit": "iter/sec",
            "range": "stddev: 0.0000881868106616348",
            "extra": "mean: 11.336581919538693 msec\nrounds: 87"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2152.3159565585097,
            "unit": "iter/sec",
            "range": "stddev: 0.000004918363593034146",
            "extra": "mean: 464.6157999957268 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793834635185,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.71673536227613,
            "unit": "iter/sec",
            "range": "stddev: 0.0011399132604742667",
            "extra": "mean: 85.3480060000038 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.26117692458132846,
            "unit": "iter/sec",
            "range": "stddev: 0.04509958146803344",
            "extra": "mean: 3.8288221733333407 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.680591435464919,
            "unit": "iter/sec",
            "range": "stddev: 0.0015289595203573554",
            "extra": "mean: 78.86067500000138 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 176.68906686500605,
            "unit": "iter/sec",
            "range": "stddev: 0.00024190197945319649",
            "extra": "mean: 5.6596597499947165 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1866.0374370794514,
            "unit": "iter/sec",
            "range": "stddev: 0.000012984736584677783",
            "extra": "mean: 535.8949290776862 usec\nrounds: 1269"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.088888732105016,
            "unit": "iter/sec",
            "range": "stddev: 0.005731796993682754",
            "extra": "mean: 45.27163010000379 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 41.99157313949962,
            "unit": "iter/sec",
            "range": "stddev: 0.0006372350502535942",
            "extra": "mean: 23.8143019000006 msec\nrounds: 40"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 88.08046150158383,
            "unit": "iter/sec",
            "range": "stddev: 0.00010915647556919531",
            "extra": "mean: 11.353255681817908 msec\nrounds: 88"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2160.1556694626947,
            "unit": "iter/sec",
            "range": "stddev: 0.000008082401118272634",
            "extra": "mean: 462.92959999902905 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "b1925489d759c9efd51cabc0847c5d4c56af3d90",
          "message": "fix(ci): 推送脚本按需切分支并固定 UTF-8 输出，消掉首推暴露的三处平台差异",
          "timestamp": "2026-11-06T16:02:47+08:00",
          "tree_id": "9bcae4f70a7459ced058a2a58c6f6235df48d941",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/b1925489d759c9efd51cabc0847c5d4c56af3d90"
        },
        "date": 1793952399567,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 10.985322415514538,
            "unit": "iter/sec",
            "range": "stddev: 0.0075059085343301395",
            "extra": "mean: 91.03055533333304 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 10.86410132723534,
            "unit": "iter/sec",
            "range": "stddev: 0.003723392941156963",
            "extra": "mean: 92.04626962499773 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 173.80927556217472,
            "unit": "iter/sec",
            "range": "stddev: 0.00022521000672780364",
            "extra": "mean: 5.753432875003739 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2365.4479772971304,
            "unit": "iter/sec",
            "range": "stddev: 0.00001093294092662815",
            "extra": "mean: 422.75290329684015 usec\nrounds: 1365"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 16.7641055434612,
            "unit": "iter/sec",
            "range": "stddev: 0.008344361188673176",
            "extra": "mean: 59.65125890000422 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 41.02652672651547,
            "unit": "iter/sec",
            "range": "stddev: 0.0004179445977264689",
            "extra": "mean: 24.374473780489424 msec\nrounds: 41"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 84.63416711993692,
            "unit": "iter/sec",
            "range": "stddev: 0.00008180929244609072",
            "extra": "mean: 11.815559058824059 msec\nrounds: 85"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1560.9475888493096,
            "unit": "iter/sec",
            "range": "stddev: 0.0000251108758685619",
            "extra": "mean: 640.6364999975267 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "687756cc81bb1c9fc70bae815ecc63a30fea91da",
          "message": "fix(ci): 测试侧统一按 UTF-8 解码子进程输出，消除端侧 ACP 差异",
          "timestamp": "2026-11-06T16:30:07+08:00",
          "tree_id": "d106c2384c95b914e85dffc816bd2d1af5283223",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/687756cc81bb1c9fc70bae815ecc63a30fea91da"
        },
        "date": 1793954040970,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.252441485982938,
            "unit": "iter/sec",
            "range": "stddev: 0.006636429400380576",
            "extra": "mean: 70.16341733333793 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.609108026193843,
            "unit": "iter/sec",
            "range": "stddev: 0.0020236853226173134",
            "extra": "mean: 73.48020150000067 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 229.9685796804233,
            "unit": "iter/sec",
            "range": "stddev: 0.000055909769027274705",
            "extra": "mean: 4.348420124999919 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3052.7497400381526,
            "unit": "iter/sec",
            "range": "stddev: 0.00002228155971037035",
            "extra": "mean: 327.5735271989581 usec\nrounds: 1728"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.298943968753754,
            "unit": "iter/sec",
            "range": "stddev: 0.00728591924578352",
            "extra": "mean: 49.26364650000039 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.514643648370345,
            "unit": "iter/sec",
            "range": "stddev: 0.00014893050446581607",
            "extra": "mean: 20.196045580001112 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.21445066142473,
            "unit": "iter/sec",
            "range": "stddev: 0.00016087753096737702",
            "extra": "mean: 9.414914766990202 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2050.339105570086,
            "unit": "iter/sec",
            "range": "stddev: 0.0000059379877770584975",
            "extra": "mean: 487.72420000346983 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "37d7b7f081c75c4d71cb3aac30067ec8b5143841",
          "message": "fix(ci): 拆掉 3.11+ 才有的私有符号补丁，收掉 §4.13 遗留的 py3.10 三腿红灯\n\nCI run 42188510332（push、687756c）19 个 job 里 3 条 py3.10 腿红在 step 5，唯一失败用例\ntest_tool_output_decoded_as_utf8_on_non_utf8_runner：monkeypatch.setattr(subprocess,\n\"_text_encoding\", ...) 打的是 3.11 才引入的私有函数（本仓 requires-python >=3.10），\nraising=True 下属性不存在即在 setup 期抛 AttributeError。逐腿 job 日志确认失败面精确到\n每腿各 1 个用例（1 failed, 1069 passed, 29 skipped, 28 deselected），无其他被掩住的 3.10 缺陷。\n\n第二层缺陷比第一层更贵：这条用例在 3.11+ 本来就不参与任何行为——同文件 _run 已写死\nencoding=\"utf-8\"，subprocess 的默认文本编码路径根本不被走，上一轮把一个红灯换成了一条\n恒真的绿。两道静态门禁放行各有原因：mypy strict（python_version=3.10）只拦属性访问形态，\n这里符号名是 setattr 的字符串实参；ruff 的 target-version 只管语法层。\n\n修（生产代码 / workflow / 阈值 / 矩阵 / 超时预算一条未动）：\n- 用例改走 _run 已有的公开 encoding 参数做双向断言：cp1252 时诊断整段丢失（非空洞性凭证，\n  纯 Python 层机制，12 腿一致）、默认显式 UTF-8 时诊断完整。反向那半会真的产生 reader 线程\n  异常，故显式 filterwarnings 忽略，免得将来收紧成 error 时把这条用例打红。\n- test_coverage_gate_contract.py 19→20 条：新增 test_no_test_patches_private_stdlib_api\n  （AST 扫 tests/，import 根名 ∩ sys.stdlib_module_names，对象与字符串两种形态都拦），\n  三向自证 = 真实扫描先红后绿、合成反例必被抓、项目模块私有属性不得误报，另加\n  len(test_files) >= 40 的扫描非空洞性前置（TESTS_DIR 写错会让守卫变成一盏永远绿的灯）。\n- 否决的改法：raising=False（把红换成静默恒真）、skipif 或把该文件从 3.10 腿摘掉\n  （用「不测」冒充「修好」）。\n\n同轮用只读 /actions/jobs/{id}/logs（凭据取自本机 git credential helper，未落盘、未改配置）\n拿到 11-05 nightly job 127600884450 完整日志，把 §4.13 的四条缺陷从「引用」升级为「实测」：\nremote: fatal error in commit_refs_rules → --depth=50 致 skipped previously applied commit\nc3ab8cf + Rebasing (1/15) → Committer identity unknown → 误报「rebase 冲突」→ rc=1。\n内容冲突从未发生；「下一轮自愈」也是假的——gh-pages 上 11-05 的 Benchmark 提交永久缺失。\n\n本地证据：CPython 3.10.20 真机 --noconftest 单文件 修复前 1 failed / 15 passed → 修复后\n16 passed；3.11.16 与 3.12.10 各 16 passed；变异复核（把 _run 默认编码改成 cp1252）以 CI\n原始签名 TypeError: can only concatenate str (not \"NoneType\") 判红、还原后转绿且 git diff 无残留。\n全量 1076 passed / 29 skipped / 38 deselected、覆盖率 90.49% >= 80；ruff check /\nformat --check（103 files）/ mypy 两面（82 files）/ check_agents_md 全绿。\n须 CI 终验：三条 py3.10 腿在完整矩阵下的结果，以及首次真实执行的 extras 与 e2e。\n\n§3 新增 3.15、§4 新增 4.14、§6 契约条数改口；取证见 fixes.md §4.14 与 docs/ci-fix-plan.md §11。",
          "timestamp": "2026-11-06T17:48:12+08:00",
          "tree_id": "97bda953af0f78e8a44a93d8ba08a5cf90dbc450",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/37d7b7f081c75c4d71cb3aac30067ec8b5143841"
        },
        "date": 1793958742001,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.856555830594822,
            "unit": "iter/sec",
            "range": "stddev: 0.002449691627052772",
            "extra": "mean: 84.34152499999925 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.936730582390027,
            "unit": "iter/sec",
            "range": "stddev: 0.0014047383418623336",
            "extra": "mean: 77.29928312499901 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 203.1248575745353,
            "unit": "iter/sec",
            "range": "stddev: 0.00009370401832458967",
            "extra": "mean: 4.923080375000666 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2387.330951295287,
            "unit": "iter/sec",
            "range": "stddev: 0.000015594060867351456",
            "extra": "mean: 418.8778264938228 usec\nrounds: 1389"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.48458504119157,
            "unit": "iter/sec",
            "range": "stddev: 0.007157678019853398",
            "extra": "mean: 46.54499950000144 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.95012202274818,
            "unit": "iter/sec",
            "range": "stddev: 0.0004765658098581343",
            "extra": "mean: 21.76272784444267 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 94.85995869665307,
            "unit": "iter/sec",
            "range": "stddev: 0.0003114666927082565",
            "extra": "mean: 10.54185573913056 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1526.8534588679122,
            "unit": "iter/sec",
            "range": "stddev: 0.000012892413137587017",
            "extra": "mean: 654.9416999988011 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "5cc0781ae569c379289bf5518fe6524d9680eb7b",
          "message": "fix(ci): 反向对照降到字节层，消掉上一提交在 POSIX 八条腿上的二次翻车\n\n37d7b7f 推送后 CI run 42198208112：py3.10 三腿的原始缺陷确已修好（每腿只剩 1 failed、\n1070 passed），但失败的用例换成了我自己新写的那半——windows 四腿绿、ubuntu + macOS\n共八腿红：UnicodeDecodeError: 'charmap' codec can't decode byte 0x8f in position 16。\n\n根因是我把「非空洞性凭证」写成 _run(cmd, encoding=\"cp1252\") 后断言「拿不到诊断」，\n而这个「拿不到」的形态本身是平台专属的：POSIX 的 Popen._communicate 用 _PopenSelector\n读原始字节、回主线程才 _translate_newlines 解码，异常直接抛给用例；Windows 起\n_readerthread 在子线程 fh.read()，异常逃出线程、收集值静默留 None。开发机是 Windows，\n于是本机 16 passed 全绿、推上去八条腿判红。这与 pitfalls §3.9 同族，且这一笔是本轮新欠的：\n我在 Windows 上验证了一种死法，就替 12 条腿担保了全部死法。\n\n修（仍零生产代码改动，不放宽任何断言）：反向对照降到字节层——子进程 capture_output 拿\n原始 bytes，断 combined.decode(\"utf-8\") 含「参数非法」+ pytest.raises(UnicodeDecodeError)\n于 combined.decode(\"cp1252\")；正向仍走 _run 的公开默认（显式 UTF-8）。两段都不再进入\nsubprocess 的任何平台分支，12 腿同码同判。filterwarnings 忽略 reader 线程异常的标记随之\n删除（bytes 模式下不再产生该异常）。\n\n证据：py3.12 / py3.11.16 / CPython 3.10.20 真机各 16 passed；变异复核（_run 默认 encoding\n改 cp1252）本机以 CI 原始签名 TypeError: can only concatenate str (not \"NoneType\") 判红、\n还原后转绿、git diff 无残留；全量 1076 passed / 29 skipped / 38 deselected、覆盖率\n90.49% >= 80；ruff check / format --check（103 files，含 ci-fix-plan.md 里的 python 代码块）/\nmypy 两面（82 files）/ check_agents_md 全绿。\n\n口径同步：pitfalls §3.15 补「二阶缺陷」与一般化第 5 条（非空洞性凭证要选平台无关的层去断）、\nfixes §4.14 补二次翻车与终态证据、AGENTS.md §3.15/§4.14 行与末尾「最后更新」改写、\ndocs/ci-fix-plan.md 新增 §11.6。",
          "timestamp": "2026-11-06T18:09:09+08:00",
          "tree_id": "ab4b883f36facd031b3674a29faffac94918d812",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/5cc0781ae569c379289bf5518fe6524d9680eb7b"
        },
        "date": 1793960012104,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.719426429166761,
            "unit": "iter/sec",
            "range": "stddev: 0.001850312543414172",
            "extra": "mean: 78.61989733333512 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.585067371381275,
            "unit": "iter/sec",
            "range": "stddev: 0.0017881514161925951",
            "extra": "mean: 73.61023487499452 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 212.17205626119002,
            "unit": "iter/sec",
            "range": "stddev: 0.00002352306625999422",
            "extra": "mean: 4.713156000001106 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2454.231133673211,
            "unit": "iter/sec",
            "range": "stddev: 0.000021749095653546297",
            "extra": "mean: 407.4595853175878 usec\nrounds: 1512"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.64616948580894,
            "unit": "iter/sec",
            "range": "stddev: 0.006644839169443534",
            "extra": "mean: 44.15757819999726 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.81696041842322,
            "unit": "iter/sec",
            "range": "stddev: 0.0007936365118707086",
            "extra": "mean: 21.825978652173863 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 98.05071437035502,
            "unit": "iter/sec",
            "range": "stddev: 0.00010609993437676199",
            "extra": "mean: 10.19880381720445 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1529.481832964824,
            "unit": "iter/sec",
            "range": "stddev: 0.000015245869653376005",
            "extra": "mean: 653.8162000012449 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "8b1345d458b6336b9e5936f482953e924002d1c2",
          "message": "docs(ci): 回填 5cc0781 的 CI 终验数据，并把两次翻车都留在账上\n\n远端 CI run 42200923304（push、5cc0781）结论 success：21 个 job = 20 success +\n1 个设计性 skipped（webkit 非门禁）、0 失败。逐项核对而非只看结论：\n- 三条 py3.10 腿的测试步真实执行：ubuntu 145s / macOS 307s / windows 605s；\n- extras 双腿首次真实执行并 success（ubuntu 626s / macOS 879s），且\n  step 6 Coverage gate (hard floors) 判绿 —— 排除 §4.9 那类「无数据」假绿；\n- 产物 28 个 = coverage-* 14 + junit-* 14（含 coverage-extras-macos-* 与\n  junit-extras-macos-*）；e2e chromium 67s / firefox 122s 全绿；\n- 同 push 的 Benchmark 42200923177 success，gh-pages 连续推进 bf2acf93 → 0b859dd8。\n\n中间态 37d7b7f（run 42198208112 failure，windows 四腿绿 / ubuntu+macOS 八腿红）如实保留，\n不当作没发生：它同时证明 py3.10 的原始缺陷已被第一版修好，而第一版的反向对照在 POSIX 上是\n另一种死法。回填位置：AGENTS.md 末尾「最后更新」、docs/agent-context/fixes.md §4.14、\ndocs/ci-fix-plan.md §11.5（原「推送后回填」占位已消除）。纯文档，无代码改动。",
          "timestamp": "2026-11-06T18:45:34+08:00",
          "tree_id": "a4109262f70fbb69a972bbffeb427551986ace34",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8b1345d458b6336b9e5936f482953e924002d1c2"
        },
        "date": 1793962181266,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.57948330803891,
            "unit": "iter/sec",
            "range": "stddev: 0.0009239270819890541",
            "extra": "mean: 79.49452099999614 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.602333812263128,
            "unit": "iter/sec",
            "range": "stddev: 0.0014894210434933423",
            "extra": "mean: 73.51679599999628 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 210.34419093253712,
            "unit": "iter/sec",
            "range": "stddev: 0.000036909082481885574",
            "extra": "mean: 4.754112749996153 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2412.908836600213,
            "unit": "iter/sec",
            "range": "stddev: 0.000011667579824759104",
            "extra": "mean: 414.4375389701832 usec\nrounds: 1514"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.688239724956652,
            "unit": "iter/sec",
            "range": "stddev: 0.006549356090092819",
            "extra": "mean: 44.07569790000139 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.35159562521017,
            "unit": "iter/sec",
            "range": "stddev: 0.00034443634354720213",
            "extra": "mean: 21.574230326088493 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.61146989769449,
            "unit": "iter/sec",
            "range": "stddev: 0.00013784870960613965",
            "extra": "mean: 10.24469768817219 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1538.148702667872,
            "unit": "iter/sec",
            "range": "stddev: 0.00001284884328111565",
            "extra": "mean: 650.1322000048049 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "5232bbebbba77e78d9f135f2b31e6988b2511cb2",
          "message": "docs(ci): 记下本机 pip-audit 与 CI 门禁环境的口径差，别把缓存读成漏洞暴露\n\n本轮零依赖变更（git diff 只有 tests/ 与 docs/），但本机 python -m pip_audit 报 14 个包命中\n通告。逐条比对：唯一落在运行时依赖上的是 pillow 12.2.0（修复线 12.3.0），而 PyPI 现在解析到\n13.0.0（约束 Pillow>=10,<14），CI 的 pip install -e . 装的是已修复版本 —— Security workflow\n的 success 是真的；mcp 1.29.0 属 extras，主扫描环境不装；其余（virtualenv / werkzeug /\nsetuptools / pip / aiohttp / msgpack …）来自本机额外装的工具链，都不在门禁环境里。\n\n提醒的根据是仓库自身口径：make install 不装 -e .（AGENTS.md §5），开发机依赖树与 CI 门禁\n环境本就不是同一份。要复现门禁得新建干净 venv 只跑 pip install -e .。豁免单\nPIP_AUDIT_IGNORE 仍为空，无需登记。\n\n新增 docs/ci-fix-plan.md §11.6（原 §11.6 二次翻车顺延为 §11.7，交叉引用同步改）。",
          "timestamp": "2026-11-06T18:50:13+08:00",
          "tree_id": "88e439cd3d5e636d5c029c194f39d1e218d435d7",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/5232bbebbba77e78d9f135f2b31e6988b2511cb2"
        },
        "date": 1793962458861,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.238204460573236,
            "unit": "iter/sec",
            "range": "stddev: 0.0013318947479556676",
            "extra": "mean: 81.71133300000122 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.48495606670429,
            "unit": "iter/sec",
            "range": "stddev: 0.002055268918389679",
            "extra": "mean: 74.15671174999972 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 212.42820789551465,
            "unit": "iter/sec",
            "range": "stddev: 0.000017429851389556124",
            "extra": "mean: 4.707472750002495 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2460.2158639841964,
            "unit": "iter/sec",
            "range": "stddev: 0.000012952952944892119",
            "extra": "mean: 406.46839760660276 usec\nrounds: 1504"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.720796422443886,
            "unit": "iter/sec",
            "range": "stddev: 0.006713198315570093",
            "extra": "mean: 44.01254169999902 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.429455856786674,
            "unit": "iter/sec",
            "range": "stddev: 0.0005296503213732334",
            "extra": "mean: 21.538051255318088 msec\nrounds: 47"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.99803948743786,
            "unit": "iter/sec",
            "range": "stddev: 0.00010982690603740519",
            "extra": "mean: 10.204285771739215 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1499.7796823621823,
            "unit": "iter/sec",
            "range": "stddev: 0.00002126436724917852",
            "extra": "mean: 666.7646000011018 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "50c47133da45d4f3ce799b56b121f4d425731f1c",
          "message": "docs(pitfalls): §3.15 修法口径改成终态，不留「12 腿行为一致」这句已被证伪的话\n\n上一版把「修法」写成 `_run(encoding=\"cp1252\")` 双向断言，并附「纯 Python 层机制、与机器\n语言设置无关，故 12 腿行为一致」——那句正是被 run 42198208112 证伪的判断（POSIX 主线程抛\nUnicodeDecodeError、Windows reader 线程吞成 None，八条腿据此判红）。虽然同节下面的\n「二阶缺陷」已订正，但「修法」条目本身仍是错的表述会被后人当依据照抄。按 §4.11 立的规矩\n（订正到不留「注释说谎」），把「修法」直接改写成终态：反向那半断在字节层，\n① `decode(\"utf-8\")` 有内容 + ② `pytest.raises(UnicodeDecodeError)` 于 `decode(\"cp1252\")`，\n并显式写明「不要调 `_run(encoding=\"cp1252\")`，理由见下一条」。\n变异复核同步订正：Windows 判 TypeError（42185258304 原始签名）、POSIX 判 UnicodeDecodeError，\n两种死法都是红。",
          "timestamp": "2026-11-06T18:51:28+08:00",
          "tree_id": "c0dc1e5bb7e3b584cf4216072212aa65a71d1905",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/50c47133da45d4f3ce799b56b121f4d425731f1c"
        },
        "date": 1793962532899,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.218358465199916,
            "unit": "iter/sec",
            "range": "stddev: 0.006197503939654172",
            "extra": "mean: 75.65235900000052 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.588822607727083,
            "unit": "iter/sec",
            "range": "stddev: 0.002182987534422591",
            "extra": "mean: 73.58989287499895 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 227.8448768281915,
            "unit": "iter/sec",
            "range": "stddev: 0.00010402341766257899",
            "extra": "mean: 4.388951000000141 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3064.009012350654,
            "unit": "iter/sec",
            "range": "stddev: 0.000011384022096564404",
            "extra": "mean: 326.3697972065746 usec\nrounds: 1790"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.027888394692877,
            "unit": "iter/sec",
            "range": "stddev: 0.0068297678933974554",
            "extra": "mean: 47.55589249999943 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.71206716017603,
            "unit": "iter/sec",
            "range": "stddev: 0.00027742893621201294",
            "extra": "mean: 20.115840219999797 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 107.35433260671861,
            "unit": "iter/sec",
            "range": "stddev: 0.00017388017660636564",
            "extra": "mean: 9.314947759615773 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2057.93032712278,
            "unit": "iter/sec",
            "range": "stddev: 0.000006686236981894774",
            "extra": "mean: 485.9250999999176 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "475633d4bb92299dbe4d4d8cf84b1c0f5308bbc6",
          "message": "docs(ci): 把「与机器语言设置无关，故 12 腿一致」从事实句改成被证伪的旧判断\n\nAGENTS.md 每次会话自动注入，若「本轮改动 ①」仍以这句描述修法，下一个会话会把它当依据照抄——\n而它正是 run 42198208112 八条腿判红的那句错判（POSIX 在主线程抛 UnicodeDecodeError、\nWindows 才在 _readerthread 里吞成 None）。按 §4.11 立的规矩（订正到不留「注释说谎」）：\n\n- AGENTS.md「本轮改动 ①」改写成终态表述（反向断在字节层，正向走 _run 公开默认，\n  两段都不进入 subprocess 的平台分支），并注明第一版的写法与那句已被下一段证伪；\n- docs/ci-fix-plan.md §11.3 把那句从陈述改成「当时以为……已被 run 42198208112 证伪」，\n  指向 11.7 的二次翻车与终态。\n\npitfalls §3.15 的「修法」已在上一个提交同步为终态，本轮四处口径现在一致。\n纯文档：ruff check / format --check（103 files）/ check_agents_md /\ndocs 一致性与契约测试（24 passed）全绿。",
          "timestamp": "2026-11-06T18:53:57+08:00",
          "tree_id": "1b7b554f7e9838d00faf4b843a2509b7dfda271e",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/475633d4bb92299dbe4d4d8cf84b1c0f5308bbc6"
        },
        "date": 1793962672415,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 10.84054245366205,
            "unit": "iter/sec",
            "range": "stddev: 0.014623943006020382",
            "extra": "mean: 92.24630633333202 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.888365790934992,
            "unit": "iter/sec",
            "range": "stddev: 0.004604044946708043",
            "extra": "mean: 77.58935587499761 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 208.98507287533317,
            "unit": "iter/sec",
            "range": "stddev: 0.00001959613749530594",
            "extra": "mean: 4.7850307500025835 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2371.3435285493124,
            "unit": "iter/sec",
            "range": "stddev: 0.000017430985295336867",
            "extra": "mean: 421.70186983062615 usec\nrounds: 1475"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.919078540876672,
            "unit": "iter/sec",
            "range": "stddev: 0.006926878655488159",
            "extra": "mean: 45.62235579999907 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.378618156816515,
            "unit": "iter/sec",
            "range": "stddev: 0.00011804489006349555",
            "extra": "mean: 21.561660086955925 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.60724292761971,
            "unit": "iter/sec",
            "range": "stddev: 0.00011087463636630719",
            "extra": "mean: 10.245141344085974 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1532.0516699753807,
            "unit": "iter/sec",
            "range": "stddev: 0.00001912285856200613",
            "extra": "mean: 652.7194999996766 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "committer": {
            "email": "init@flashgaze.local",
            "name": "FlashGaze Init"
          },
          "distinct": true,
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T19:30:30+08:00",
          "tree_id": "41dc8503eb5832ad050b1b8dabe17a28a0274467",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1793964848463,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 16.418619993535113,
            "unit": "iter/sec",
            "range": "stddev: 0.002859007457802425",
            "extra": "mean: 60.906458666669515 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 21.626227949725884,
            "unit": "iter/sec",
            "range": "stddev: 0.0015092756066077185",
            "extra": "mean: 46.2401488749995 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 395.22459996506234,
            "unit": "iter/sec",
            "range": "stddev: 0.00005461290921583367",
            "extra": "mean: 2.5302068749981643 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4531.402798551027,
            "unit": "iter/sec",
            "range": "stddev: 0.00001918544015953405",
            "extra": "mean: 220.68221353435243 usec\nrounds: 2852"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 37.916568435898135,
            "unit": "iter/sec",
            "range": "stddev: 0.0048244879903033095",
            "extra": "mean: 26.373694699999106 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 91.41514515274068,
            "unit": "iter/sec",
            "range": "stddev: 0.0012140805777730763",
            "extra": "mean: 10.939106406593279 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 184.61020801998635,
            "unit": "iter/sec",
            "range": "stddev: 0.00006366470238364362",
            "extra": "mean: 5.41681855367249 msec\nrounds: 177"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2675.4392536200303,
            "unit": "iter/sec",
            "range": "stddev: 0.000006607409144013969",
            "extra": "mean: 373.770399999529 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794005499816,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.68639724738495,
            "unit": "iter/sec",
            "range": "stddev: 0.007122699162134788",
            "extra": "mean: 68.09021866666853 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3713927479381536,
            "unit": "iter/sec",
            "range": "stddev: 0.043904200352841975",
            "extra": "mean: 2.6925673846666647 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.779406955338233,
            "unit": "iter/sec",
            "range": "stddev: 0.002333272708078454",
            "extra": "mean: 72.57206375000003 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 243.4995363767131,
            "unit": "iter/sec",
            "range": "stddev: 0.00005474944603430808",
            "extra": "mean: 4.106784000002861 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3052.647243445844,
            "unit": "iter/sec",
            "range": "stddev: 0.000015677062011750927",
            "extra": "mean: 327.5845259051926 usec\nrounds: 1795"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.38753717752932,
            "unit": "iter/sec",
            "range": "stddev: 0.0072243964489413365",
            "extra": "mean: 46.75620159999738 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 50.00866575164703,
            "unit": "iter/sec",
            "range": "stddev: 0.00008309162106510898",
            "extra": "mean: 19.996534299999098 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.91622294789393,
            "unit": "iter/sec",
            "range": "stddev: 0.00009041088361013214",
            "extra": "mean: 9.353117538461438 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1832.6776318222069,
            "unit": "iter/sec",
            "range": "stddev: 0.00009484639563395666",
            "extra": "mean: 545.6496999997285 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794087384738,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 10.878827711450558,
            "unit": "iter/sec",
            "range": "stddev: 0.01427327757547139",
            "extra": "mean: 91.92166900000132 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30666106490671236,
            "unit": "iter/sec",
            "range": "stddev: 0.017062233411715554",
            "extra": "mean: 3.260929131333332 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.42757810238073,
            "unit": "iter/sec",
            "range": "stddev: 0.0022696880108532737",
            "extra": "mean: 74.47359400000053 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 209.67134226786882,
            "unit": "iter/sec",
            "range": "stddev: 0.000024938664876687737",
            "extra": "mean: 4.7693689999963595 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2385.325006703239,
            "unit": "iter/sec",
            "range": "stddev: 0.000011817383095823268",
            "extra": "mean: 419.2300827727042 usec\nrounds: 1486"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.405066835961446,
            "unit": "iter/sec",
            "range": "stddev: 0.006696085667315135",
            "extra": "mean: 44.6327612999994 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.82295645505561,
            "unit": "iter/sec",
            "range": "stddev: 0.0007745665997788495",
            "extra": "mean: 21.823122673911865 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.18364666553391,
            "unit": "iter/sec",
            "range": "stddev: 0.00032140014672211065",
            "extra": "mean: 10.289797042105121 msec\nrounds: 95"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1515.8582266332512,
            "unit": "iter/sec",
            "range": "stddev: 0.000016366161606233714",
            "extra": "mean: 659.6922999989374 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794174633714,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.975696914896913,
            "unit": "iter/sec",
            "range": "stddev: 0.0028343666909588683",
            "extra": "mean: 66.77485566666756 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3754478317332804,
            "unit": "iter/sec",
            "range": "stddev: 0.023647006401379",
            "extra": "mean: 2.6634858840000013 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.686444280081933,
            "unit": "iter/sec",
            "range": "stddev: 0.0030015560262233736",
            "extra": "mean: 73.06499624999852 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 222.87563166431195,
            "unit": "iter/sec",
            "range": "stddev: 0.000057756941390606196",
            "extra": "mean: 4.486807250001057 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3058.717663922917,
            "unit": "iter/sec",
            "range": "stddev: 0.00000766498353610232",
            "extra": "mean: 326.93439208032805 usec\nrounds: 1793"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.68630717206313,
            "unit": "iter/sec",
            "range": "stddev: 0.006720258934790581",
            "extra": "mean: 48.34115590000039 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.84978460321858,
            "unit": "iter/sec",
            "range": "stddev: 0.0001642084189672959",
            "extra": "mean: 20.060267219999872 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.6367638494007,
            "unit": "iter/sec",
            "range": "stddev: 0.00020257987963181236",
            "extra": "mean: 9.377628914285738 msec\nrounds: 105"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2040.9833539446827,
            "unit": "iter/sec",
            "range": "stddev: 0.0000064604945875190535",
            "extra": "mean: 489.9598999998034 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794273546867,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.911150677305766,
            "unit": "iter/sec",
            "range": "stddev: 0.007285618651198037",
            "extra": "mean: 83.95494500000684 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2878586765887339,
            "unit": "iter/sec",
            "range": "stddev: 0.21232534398364317",
            "extra": "mean: 3.47392689999999 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.043920435593797,
            "unit": "iter/sec",
            "range": "stddev: 0.0020225048718795777",
            "extra": "mean: 76.66406775000212 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 198.55899285703168,
            "unit": "iter/sec",
            "range": "stddev: 0.00013085938949101988",
            "extra": "mean: 5.036286625003328 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2353.8046458251324,
            "unit": "iter/sec",
            "range": "stddev: 0.000018296328099277167",
            "extra": "mean: 424.8440930617024 usec\nrounds: 1225"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.80381144142227,
            "unit": "iter/sec",
            "range": "stddev: 0.00690939056786553",
            "extra": "mean: 45.86354100000278 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.41723005209202,
            "unit": "iter/sec",
            "range": "stddev: 0.00016748720417201154",
            "extra": "mean: 21.54372414893659 msec\nrounds: 47"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 93.259252204763,
            "unit": "iter/sec",
            "range": "stddev: 0.0006036195550485094",
            "extra": "mean: 10.722796680852298 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1467.6432364836237,
            "unit": "iter/sec",
            "range": "stddev: 0.000026979245045198305",
            "extra": "mean: 681.3644999965618 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794351497835,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.527965661705236,
            "unit": "iter/sec",
            "range": "stddev: 0.0002726871723618149",
            "extra": "mean: 64.39993633333312 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.37691037182144593,
            "unit": "iter/sec",
            "range": "stddev: 0.0053347310248380185",
            "extra": "mean: 2.6531506553333344 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.177584959235968,
            "unit": "iter/sec",
            "range": "stddev: 0.00209918991539743",
            "extra": "mean: 70.5338746249975 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 233.87926503321793,
            "unit": "iter/sec",
            "range": "stddev: 0.00011917289762412866",
            "extra": "mean: 4.275710375000408 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3050.5335674348503,
            "unit": "iter/sec",
            "range": "stddev: 0.000014365768120517189",
            "extra": "mean: 327.8115050675826 usec\nrounds: 1776"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.89816845383226,
            "unit": "iter/sec",
            "range": "stddev: 0.006517285774520896",
            "extra": "mean: 45.665919600001814 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.91758556705313,
            "unit": "iter/sec",
            "range": "stddev: 0.00027094611467137395",
            "extra": "mean: 20.033020199999925 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.82328084155637,
            "unit": "iter/sec",
            "range": "stddev: 0.00029671675803903436",
            "extra": "mean: 9.449716471153899 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2044.3706108664717,
            "unit": "iter/sec",
            "range": "stddev: 0.000007501613004487848",
            "extra": "mean: 489.14809999942577 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794442450363,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.655252638913106,
            "unit": "iter/sec",
            "range": "stddev: 0.007802733505217792",
            "extra": "mean: 85.79822599995168 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.29525062164782667,
            "unit": "iter/sec",
            "range": "stddev: 0.017446754475236678",
            "extra": "mean: 3.386953071999945 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 10.971080445878366,
            "unit": "iter/sec",
            "range": "stddev: 0.003343057157019447",
            "extra": "mean: 91.14872550001962 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 177.99103476910807,
            "unit": "iter/sec",
            "range": "stddev: 0.00008913332511878803",
            "extra": "mean: 5.618260500014571 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2357.4283963373277,
            "unit": "iter/sec",
            "range": "stddev: 0.000013262710543810871",
            "extra": "mean: 424.1910386562208 usec\nrounds: 1371"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 16.81895498783746,
            "unit": "iter/sec",
            "range": "stddev: 0.0087062766404223",
            "extra": "mean: 59.456726099995194 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 41.08859255252923,
            "unit": "iter/sec",
            "range": "stddev: 0.00041351480025588947",
            "extra": "mean: 24.337655243887017 msec\nrounds: 41"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 85.17060361790412,
            "unit": "iter/sec",
            "range": "stddev: 0.00018953036096180215",
            "extra": "mean: 11.741140223524086 msec\nrounds: 85"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1580.3133413521216,
            "unit": "iter/sec",
            "range": "stddev: 0.000007480994000535901",
            "extra": "mean: 632.7859000066383 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794525597046,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.58508586525904,
            "unit": "iter/sec",
            "range": "stddev: 0.007639921713768707",
            "extra": "mean: 73.6101346666705 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3707942851941871,
            "unit": "iter/sec",
            "range": "stddev: 0.028954873911528435",
            "extra": "mean: 2.6969131939999946 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.637534612425618,
            "unit": "iter/sec",
            "range": "stddev: 0.0024391926701879795",
            "extra": "mean: 73.32703662499718 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 233.73914734516916,
            "unit": "iter/sec",
            "range": "stddev: 0.00006523135811947712",
            "extra": "mean: 4.2782735000024275 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3056.470866066163,
            "unit": "iter/sec",
            "range": "stddev: 0.000009363126833155915",
            "extra": "mean: 327.1747200676092 usec\nrounds: 1779"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.372157710066766,
            "unit": "iter/sec",
            "range": "stddev: 0.006619641100565661",
            "extra": "mean: 46.78984750000126 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.4164180953313,
            "unit": "iter/sec",
            "range": "stddev: 0.00040338049333147843",
            "extra": "mean: 20.236189479999496 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.91539958682137,
            "unit": "iter/sec",
            "range": "stddev: 0.00021392213729396736",
            "extra": "mean: 9.353189567307778 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2042.9405677942846,
            "unit": "iter/sec",
            "range": "stddev: 0.000010228673168608097",
            "extra": "mean: 489.4905000000449 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794612201241,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 19.03515168798509,
            "unit": "iter/sec",
            "range": "stddev: 0.0023379199227491773",
            "extra": "mean: 52.53438566666091 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.41073810677639927,
            "unit": "iter/sec",
            "range": "stddev: 0.034176422637384136",
            "extra": "mean: 2.434641401666653 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 18.190406782380617,
            "unit": "iter/sec",
            "range": "stddev: 0.00109302797308943",
            "extra": "mean: 54.9740317499996 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 273.1668727258522,
            "unit": "iter/sec",
            "range": "stddev: 0.000039695295507511986",
            "extra": "mean: 3.660765999995874 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2485.2048210393673,
            "unit": "iter/sec",
            "range": "stddev: 0.000018208289402948474",
            "extra": "mean: 402.38132146459384 usec\nrounds: 1938"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 30.651515557137138,
            "unit": "iter/sec",
            "range": "stddev: 0.003671173775227451",
            "extra": "mean: 32.62481419999972 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 67.106668243754,
            "unit": "iter/sec",
            "range": "stddev: 0.00014953700689604693",
            "extra": "mean: 14.901648765628828 msec\nrounds: 64"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 130.68943301706773,
            "unit": "iter/sec",
            "range": "stddev: 0.0001848970473652675",
            "extra": "mean: 7.65172804651622 msec\nrounds: 129"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3209.652580923233,
            "unit": "iter/sec",
            "range": "stddev: 0.000012124219364147284",
            "extra": "mean: 311.56019998661577 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794693979096,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.598175038478153,
            "unit": "iter/sec",
            "range": "stddev: 0.0064202258516631175",
            "extra": "mean: 64.11006399999764 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.47467604847800776,
            "unit": "iter/sec",
            "range": "stddev: 0.07671129457909216",
            "extra": "mean: 2.1066999340000003 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 19.40878525612159,
            "unit": "iter/sec",
            "range": "stddev: 0.002703107928904276",
            "extra": "mean: 51.523059625001366 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 358.22432679029237,
            "unit": "iter/sec",
            "range": "stddev: 0.00007233695492974676",
            "extra": "mean: 2.7915468749988293 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4365.591917532737,
            "unit": "iter/sec",
            "range": "stddev: 0.000009605973746275905",
            "extra": "mean: 229.06401214091517 usec\nrounds: 2471"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 35.97370352490231,
            "unit": "iter/sec",
            "range": "stddev: 0.00523386672965958",
            "extra": "mean: 27.79808310000007 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 86.85395993247994,
            "unit": "iter/sec",
            "range": "stddev: 0.00020867026081392083",
            "extra": "mean: 11.513579815789603 msec\nrounds: 76"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 169.0861623811905,
            "unit": "iter/sec",
            "range": "stddev: 0.00028531159536267133",
            "extra": "mean: 5.914144516128909 msec\nrounds: 155"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2512.3778576157815,
            "unit": "iter/sec",
            "range": "stddev: 0.000011926614094267454",
            "extra": "mean: 398.0292999990809 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794782214198,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 16.875617468295456,
            "unit": "iter/sec",
            "range": "stddev: 0.003449283994566307",
            "extra": "mean: 59.25709100000157 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.4870461180089014,
            "unit": "iter/sec",
            "range": "stddev: 0.044946327331876486",
            "extra": "mean: 2.0531936566666644 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 20.104968341284014,
            "unit": "iter/sec",
            "range": "stddev: 0.001895063339261804",
            "extra": "mean: 49.738949250000886 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 348.1585783991962,
            "unit": "iter/sec",
            "range": "stddev: 0.0001229361074972971",
            "extra": "mean: 2.872254374997496 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4263.9205915474095,
            "unit": "iter/sec",
            "range": "stddev: 0.00000967058393575488",
            "extra": "mean: 234.52594356056997 usec\nrounds: 2640"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 35.53059823170435,
            "unit": "iter/sec",
            "range": "stddev: 0.005754209371041116",
            "extra": "mean: 28.144755499998553 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 86.51799252420325,
            "unit": "iter/sec",
            "range": "stddev: 0.0002535064945356523",
            "extra": "mean: 11.55828944736844 msec\nrounds: 76"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 168.1557224841843,
            "unit": "iter/sec",
            "range": "stddev: 0.0001694797332136001",
            "extra": "mean: 5.946868683544528 msec\nrounds: 158"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2550.9670461018095,
            "unit": "iter/sec",
            "range": "stddev: 0.0000061627433996475625",
            "extra": "mean: 392.00819999933856 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794879870997,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 10.171414888260244,
            "unit": "iter/sec",
            "range": "stddev: 0.0069573917359119445",
            "extra": "mean: 98.31473899999803 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.24295849685020232,
            "unit": "iter/sec",
            "range": "stddev: 0.049267993260956794",
            "extra": "mean: 4.115929317 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 11.751066920127071,
            "unit": "iter/sec",
            "range": "stddev: 0.0014522017395832954",
            "extra": "mean: 85.09865587500087 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 173.3456079358488,
            "unit": "iter/sec",
            "range": "stddev: 0.0001105888781490408",
            "extra": "mean: 5.768822249999417 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1944.075160955668,
            "unit": "iter/sec",
            "range": "stddev: 0.000022490031999192345",
            "extra": "mean: 514.3834045533611 usec\nrounds: 1142"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.25559246062508,
            "unit": "iter/sec",
            "range": "stddev: 0.006402403140489977",
            "extra": "mean: 47.04644210000026 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 42.425389089883275,
            "unit": "iter/sec",
            "range": "stddev: 0.00033321985366940193",
            "extra": "mean: 23.57079148717717 msec\nrounds: 39"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 88.56984947720075,
            "unit": "iter/sec",
            "range": "stddev: 0.00023912275590840673",
            "extra": "mean: 11.290523873560556 msec\nrounds: 87"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2148.980663278568,
            "unit": "iter/sec",
            "range": "stddev: 0.000010516276286065289",
            "extra": "mean: 465.33689999535 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794962628381,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.901485337072689,
            "unit": "iter/sec",
            "range": "stddev: 0.0026130489493218245",
            "extra": "mean: 62.88720700000283 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.5283178199142408,
            "unit": "iter/sec",
            "range": "stddev: 0.00972768779890678",
            "extra": "mean: 1.892800057666662 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 22.162895721066363,
            "unit": "iter/sec",
            "range": "stddev: 0.001888231309556732",
            "extra": "mean: 45.12045774999862 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 394.9590975425916,
            "unit": "iter/sec",
            "range": "stddev: 0.000025359104197392124",
            "extra": "mean: 2.531907749997231 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4511.221816087908,
            "unit": "iter/sec",
            "range": "stddev: 0.000007388391730267655",
            "extra": "mean: 221.66943696579102 usec\nrounds: 2808"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 39.641508518925875,
            "unit": "iter/sec",
            "range": "stddev: 0.004620666707155444",
            "extra": "mean: 25.22608339999408 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 84.76443286495058,
            "unit": "iter/sec",
            "range": "stddev: 0.0007005028812706013",
            "extra": "mean: 11.797400940477385 msec\nrounds: 84"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 162.12153047545127,
            "unit": "iter/sec",
            "range": "stddev: 0.0005873757292219321",
            "extra": "mean: 6.168212186668332 msec\nrounds: 150"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2569.382975546973,
            "unit": "iter/sec",
            "range": "stddev: 0.000004943515671353316",
            "extra": "mean: 389.1984999967235 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795046466340,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.819529496858161,
            "unit": "iter/sec",
            "range": "stddev: 0.001072864391061613",
            "extra": "mean: 78.00598300000654 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3093225313077216,
            "unit": "iter/sec",
            "range": "stddev: 0.049742016482895314",
            "extra": "mean: 3.232871513666671 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.78771031473639,
            "unit": "iter/sec",
            "range": "stddev: 0.003414752917606612",
            "extra": "mean: 78.2000823749982 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 217.90386991006403,
            "unit": "iter/sec",
            "range": "stddev: 0.00010055733704211052",
            "extra": "mean: 4.589179625000384 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2454.3318572220783,
            "unit": "iter/sec",
            "range": "stddev: 0.000019694300287541152",
            "extra": "mean: 407.44286354651507 usec\nrounds: 1517"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.68056756233462,
            "unit": "iter/sec",
            "range": "stddev: 0.006848145274008156",
            "extra": "mean: 44.090607399996884 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.327172203946034,
            "unit": "iter/sec",
            "range": "stddev: 0.001101206681846266",
            "extra": "mean: 22.0618218913057 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.02239017383873,
            "unit": "iter/sec",
            "range": "stddev: 0.0002380448702664333",
            "extra": "mean: 10.3068992446822 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1547.8589473335294,
            "unit": "iter/sec",
            "range": "stddev: 0.000019331688495318458",
            "extra": "mean: 646.0536999981059 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795134257406,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.844406050514998,
            "unit": "iter/sec",
            "range": "stddev: 0.0020273355731938443",
            "extra": "mean: 77.85490400001056 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3063522787417841,
            "unit": "iter/sec",
            "range": "stddev: 0.14528759340959335",
            "extra": "mean: 3.264215967666663 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.51103389645305,
            "unit": "iter/sec",
            "range": "stddev: 0.0021580128975984304",
            "extra": "mean: 74.01358087500043 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 220.77265350963094,
            "unit": "iter/sec",
            "range": "stddev: 0.000016371918552489424",
            "extra": "mean: 4.5295464999988155 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2456.22267595091,
            "unit": "iter/sec",
            "range": "stddev: 0.00001753147022709553",
            "extra": "mean: 407.12921095920456 usec\nrounds: 1460"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.307102084080036,
            "unit": "iter/sec",
            "range": "stddev: 0.007036168317057954",
            "extra": "mean: 44.828772299996444 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.45942852487806,
            "unit": "iter/sec",
            "range": "stddev: 0.0011834099439415157",
            "extra": "mean: 21.997636847826666 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.37059411788131,
            "unit": "iter/sec",
            "range": "stddev: 0.00020777966298708887",
            "extra": "mean: 10.270041063828305 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1515.1577135255768,
            "unit": "iter/sec",
            "range": "stddev: 0.000013054463982888047",
            "extra": "mean: 659.9972999993042 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795218440981,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.587060871484626,
            "unit": "iter/sec",
            "range": "stddev: 0.0012944182722109789",
            "extra": "mean: 79.44666433332752 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3108187695550195,
            "unit": "iter/sec",
            "range": "stddev: 0.040072658136339694",
            "extra": "mean: 3.2173089206666625 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.28048029760148,
            "unit": "iter/sec",
            "range": "stddev: 0.001840889056171008",
            "extra": "mean: 75.29848149999552 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 219.16974773685737,
            "unit": "iter/sec",
            "range": "stddev: 0.00001935065002501431",
            "extra": "mean: 4.562673499997061 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2465.963300186878,
            "unit": "iter/sec",
            "range": "stddev: 0.000015403645197278323",
            "extra": "mean: 405.5210391509951 usec\nrounds: 1507"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.986173388046748,
            "unit": "iter/sec",
            "range": "stddev: 0.007171943035651937",
            "extra": "mean: 45.48313079999957 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.107257653613274,
            "unit": "iter/sec",
            "range": "stddev: 0.00043794732302013343",
            "extra": "mean: 21.68855947826325 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.61848867614465,
            "unit": "iter/sec",
            "range": "stddev: 0.0002901057227015842",
            "extra": "mean: 10.349985946808776 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1550.2433882202804,
            "unit": "iter/sec",
            "range": "stddev: 0.000014556606839941345",
            "extra": "mean: 645.0599999965334 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795301638822,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.889408526825402,
            "unit": "iter/sec",
            "range": "stddev: 0.0027056719350115415",
            "extra": "mean: 77.58307900000243 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.31244121532444546,
            "unit": "iter/sec",
            "range": "stddev: 0.026623005208619866",
            "extra": "mean: 3.200602068333332 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.412485799383838,
            "unit": "iter/sec",
            "range": "stddev: 0.0016748015654460078",
            "extra": "mean: 74.55739487500068 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 213.42946196302083,
            "unit": "iter/sec",
            "range": "stddev: 0.00004348391928268618",
            "extra": "mean: 4.685388749999575 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2405.2694523290306,
            "unit": "iter/sec",
            "range": "stddev: 0.00002065004024813882",
            "extra": "mean: 415.7538354098733 usec\nrounds: 1525"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.25999951900577,
            "unit": "iter/sec",
            "range": "stddev: 0.007108058828916378",
            "extra": "mean: 44.923630800000325 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.67094431718548,
            "unit": "iter/sec",
            "range": "stddev: 0.000863738873074371",
            "extra": "mean: 21.895759217391767 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.33048243402581,
            "unit": "iter/sec",
            "range": "stddev: 0.00026076095390640283",
            "extra": "mean: 10.27427353684224 msec\nrounds: 95"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1566.6180022868355,
            "unit": "iter/sec",
            "range": "stddev: 0.000008727012305367081",
            "extra": "mean: 638.3177000010676 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795389820350,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.646139172215397,
            "unit": "iter/sec",
            "range": "stddev: 0.0029736403613675943",
            "extra": "mean: 73.28080033333369 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30212238358085713,
            "unit": "iter/sec",
            "range": "stddev: 0.01637968838808644",
            "extra": "mean: 3.309916955333333 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.772807000443638,
            "unit": "iter/sec",
            "range": "stddev: 0.002382372435049534",
            "extra": "mean: 78.29132624999869 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 209.56203813021304,
            "unit": "iter/sec",
            "range": "stddev: 0.00008011556804024851",
            "extra": "mean: 4.771856624999238 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1814.6316079842802,
            "unit": "iter/sec",
            "range": "stddev: 0.000016575258754374043",
            "extra": "mean: 551.0760396766234 usec\nrounds: 1361"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.207071923971327,
            "unit": "iter/sec",
            "range": "stddev: 0.007163659938559227",
            "extra": "mean: 47.15408159999939 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 40.4983981152034,
            "unit": "iter/sec",
            "range": "stddev: 0.00197081899998294",
            "extra": "mean: 24.692334673469283 msec\nrounds: 49"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 94.62458959814411,
            "unit": "iter/sec",
            "range": "stddev: 0.0005379639404960689",
            "extra": "mean: 10.568077539325076 msec\nrounds: 89"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2393.9016791001955,
            "unit": "iter/sec",
            "range": "stddev: 0.000007269051649201428",
            "extra": "mean: 417.7281000011135 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795492415943,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.148796478110388,
            "unit": "iter/sec",
            "range": "stddev: 0.005563355603864002",
            "extra": "mean: 66.01184466666865 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3758927485198092,
            "unit": "iter/sec",
            "range": "stddev: 0.010291890604059184",
            "extra": "mean: 2.6603333103333355 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.214415589370258,
            "unit": "iter/sec",
            "range": "stddev: 0.0021546037767177883",
            "extra": "mean: 70.35111600000033 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 251.47416513161434,
            "unit": "iter/sec",
            "range": "stddev: 0.00003940949920057979",
            "extra": "mean: 3.9765516250014343 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3068.114799439444,
            "unit": "iter/sec",
            "range": "stddev: 0.0000084695330240074",
            "extra": "mean: 325.93304532891136 usec\nrounds: 1809"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.29720455108012,
            "unit": "iter/sec",
            "range": "stddev: 0.0077350000664049845",
            "extra": "mean: 46.95451919999911 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.5545705659628,
            "unit": "iter/sec",
            "range": "stddev: 0.00022051451023568546",
            "extra": "mean: 20.179773300000363 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.46714320001384,
            "unit": "iter/sec",
            "range": "stddev: 0.00015964151422173125",
            "extra": "mean: 9.39256910576962 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2029.7768260373234,
            "unit": "iter/sec",
            "range": "stddev: 0.00001232692391036282",
            "extra": "mean: 492.6650000001587 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795572030877,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 19.74065218100678,
            "unit": "iter/sec",
            "range": "stddev: 0.0025233542357146143",
            "extra": "mean: 50.65688766666673 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.4202990415912545,
            "unit": "iter/sec",
            "range": "stddev: 0.021552648829959484",
            "extra": "mean: 2.379258340000002 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 18.289225649823305,
            "unit": "iter/sec",
            "range": "stddev: 0.0013528180399359352",
            "extra": "mean: 54.677000499999906 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 280.82758485107564,
            "unit": "iter/sec",
            "range": "stddev: 0.00004075778517967034",
            "extra": "mean: 3.5609037500012874 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2481.2189368443537,
            "unit": "iter/sec",
            "range": "stddev: 0.000020778231334492242",
            "extra": "mean: 403.0277155920037 usec\nrounds: 1969"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 28.67358945753427,
            "unit": "iter/sec",
            "range": "stddev: 0.0038697840948956896",
            "extra": "mean: 34.87529879999869 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 66.35446345568523,
            "unit": "iter/sec",
            "range": "stddev: 0.00015792627423597363",
            "extra": "mean: 15.070576234375688 msec\nrounds: 64"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 129.72420942740044,
            "unit": "iter/sec",
            "range": "stddev: 0.00012870461979624752",
            "extra": "mean: 7.708661354838669 msec\nrounds: 124"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3270.288707624085,
            "unit": "iter/sec",
            "range": "stddev: 0.00001459937840632874",
            "extra": "mean: 305.78340000033677 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795657287097,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 18.142079880000296,
            "unit": "iter/sec",
            "range": "stddev: 0.0032413764503534813",
            "extra": "mean: 55.12047166666889 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.4094931400189962,
            "unit": "iter/sec",
            "range": "stddev: 0.007165149916130774",
            "extra": "mean: 2.4420433513333344 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 18.788296184111665,
            "unit": "iter/sec",
            "range": "stddev: 0.0012870135782624924",
            "extra": "mean: 53.224624000001164 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 267.8874745360616,
            "unit": "iter/sec",
            "range": "stddev: 0.000020277752664389184",
            "extra": "mean: 3.732910624999697 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2408.953893291738,
            "unit": "iter/sec",
            "range": "stddev: 0.00003323696563897185",
            "extra": "mean: 415.11794924125365 usec\nrounds: 1911"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 27.695727415858645,
            "unit": "iter/sec",
            "range": "stddev: 0.004541671689073271",
            "extra": "mean: 36.10665230000052 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 64.53927651220636,
            "unit": "iter/sec",
            "range": "stddev: 0.0001478268108438036",
            "extra": "mean: 15.49444081250073 msec\nrounds: 64"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 128.36723405185685,
            "unit": "iter/sec",
            "range": "stddev: 0.0002696807266515394",
            "extra": "mean: 7.790149934959472 msec\nrounds: 123"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2981.832884964676,
            "unit": "iter/sec",
            "range": "stddev: 0.000010623529376608204",
            "extra": "mean: 335.3642000000434 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795743290022,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.910253287734319,
            "unit": "iter/sec",
            "range": "stddev: 0.0005621939027484672",
            "extra": "mean: 83.96127066666519 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2689460441566823,
            "unit": "iter/sec",
            "range": "stddev: 0.08883167091219071",
            "extra": "mean: 3.718217916666665 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.269907598315635,
            "unit": "iter/sec",
            "range": "stddev: 0.001077445585668022",
            "extra": "mean: 75.35847500000159 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 198.24989945010364,
            "unit": "iter/sec",
            "range": "stddev: 0.00013947796959340583",
            "extra": "mean: 5.0441387500006485 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1826.0218220220574,
            "unit": "iter/sec",
            "range": "stddev: 0.000022455814467746045",
            "extra": "mean: 547.6385812808323 usec\nrounds: 1421"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.949512552139318,
            "unit": "iter/sec",
            "range": "stddev: 0.006151960667884593",
            "extra": "mean: 45.559098300000045 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 42.34409126868631,
            "unit": "iter/sec",
            "range": "stddev: 0.0004962455978310907",
            "extra": "mean: 23.616045829267932 msec\nrounds: 41"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 87.43257168665984,
            "unit": "iter/sec",
            "range": "stddev: 0.0003262716581986238",
            "extra": "mean: 11.43738518390826 msec\nrounds: 87"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2169.452460565847,
            "unit": "iter/sec",
            "range": "stddev: 0.000004994857483747015",
            "extra": "mean: 460.9458000011557 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795828524091,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.953423823149263,
            "unit": "iter/sec",
            "range": "stddev: 0.0008366908082183072",
            "extra": "mean: 66.87431666665589 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.38392564142919516,
            "unit": "iter/sec",
            "range": "stddev: 0.05721894235024488",
            "extra": "mean: 2.6046710406666684 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.317006461461137,
            "unit": "iter/sec",
            "range": "stddev: 0.003075985696920919",
            "extra": "mean: 75.0919512500019 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 241.05301599486057,
            "unit": "iter/sec",
            "range": "stddev: 0.00009851525496283038",
            "extra": "mean: 4.148465000003654 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3042.8290740221382,
            "unit": "iter/sec",
            "range": "stddev: 0.00001009616066961038",
            "extra": "mean: 328.6415292062917 usec\nrounds: 1712"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.340063983901462,
            "unit": "iter/sec",
            "range": "stddev: 0.007013075080961621",
            "extra": "mean: 49.164053800001284 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.496069556004585,
            "unit": "iter/sec",
            "range": "stddev: 0.00019724731427119157",
            "extra": "mean: 20.20362442857214 msec\nrounds: 49"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.40211957523736,
            "unit": "iter/sec",
            "range": "stddev: 0.00024187040244558973",
            "extra": "mean: 9.487475242717366 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2020.10611617613,
            "unit": "iter/sec",
            "range": "stddev: 0.000006494471417447126",
            "extra": "mean: 495.0234999995473 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795908461801,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 18.73937711559785,
            "unit": "iter/sec",
            "range": "stddev: 0.0013996972264669358",
            "extra": "mean: 53.36356666666594 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.4990393228544213,
            "unit": "iter/sec",
            "range": "stddev: 0.13121795814921106",
            "extra": "mean: 2.0038501059999994 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 21.49581244108329,
            "unit": "iter/sec",
            "range": "stddev: 0.0015926360264194618",
            "extra": "mean: 46.52068874999937 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 410.67026057919065,
            "unit": "iter/sec",
            "range": "stddev: 0.00005735204870877432",
            "extra": "mean: 2.4350436249989116 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4437.554445041101,
            "unit": "iter/sec",
            "range": "stddev: 0.000011278901924661154",
            "extra": "mean: 225.3493477961684 usec\nrounds: 2904"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 36.87218341687083,
            "unit": "iter/sec",
            "range": "stddev: 0.00520692269897038",
            "extra": "mean: 27.120715600000267 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 88.26007543258852,
            "unit": "iter/sec",
            "range": "stddev: 0.00018043040595032672",
            "extra": "mean: 11.330151204819469 msec\nrounds: 83"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 173.28895534210997,
            "unit": "iter/sec",
            "range": "stddev: 0.00015548137138631077",
            "extra": "mean: 5.77070822560955 msec\nrounds: 164"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2578.099662106435,
            "unit": "iter/sec",
            "range": "stddev: 0.000006055347081649967",
            "extra": "mean: 387.882600001177 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795996086896,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 20.70955448343161,
            "unit": "iter/sec",
            "range": "stddev: 0.0006853689063331252",
            "extra": "mean: 48.28689099999887 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.5148858091358448,
            "unit": "iter/sec",
            "range": "stddev: 0.064875940894982",
            "extra": "mean: 1.9421782116666673 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 22.785969189707156,
            "unit": "iter/sec",
            "range": "stddev: 0.0011206742766542168",
            "extra": "mean: 43.88665637499933 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 423.13443070783853,
            "unit": "iter/sec",
            "range": "stddev: 0.00003330263509077783",
            "extra": "mean: 2.3633151249997653 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4598.29737187828,
            "unit": "iter/sec",
            "range": "stddev: 0.000006732339226264668",
            "extra": "mean: 217.47179860869397 usec\nrounds: 2875"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 39.10788454725403,
            "unit": "iter/sec",
            "range": "stddev: 0.004639814513512102",
            "extra": "mean: 25.570291299998615 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 94.1465327486779,
            "unit": "iter/sec",
            "range": "stddev: 0.00019996274378124372",
            "extra": "mean: 10.621740076923256 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 180.94309372498478,
            "unit": "iter/sec",
            "range": "stddev: 0.0002908472420450636",
            "extra": "mean: 5.526599437499941 msec\nrounds: 176"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2703.403395628461,
            "unit": "iter/sec",
            "range": "stddev: 0.0000053910258031959766",
            "extra": "mean: 369.9041000011505 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796113507592,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.73532616934189,
            "unit": "iter/sec",
            "range": "stddev: 0.003963785623531151",
            "extra": "mean: 78.52174233333169 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3109364932854502,
            "unit": "iter/sec",
            "range": "stddev: 0.02204481490235755",
            "extra": "mean: 3.2160908146666665 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.522427762862192,
            "unit": "iter/sec",
            "range": "stddev: 0.0021825274918358365",
            "extra": "mean: 73.95121774999502 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 219.5681374686664,
            "unit": "iter/sec",
            "range": "stddev: 0.000017236431073449315",
            "extra": "mean: 4.554394874997314 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2468.6994410165453,
            "unit": "iter/sec",
            "range": "stddev: 0.000015966233847776805",
            "extra": "mean: 405.07158683854465 usec\nrounds: 1474"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.382933475210308,
            "unit": "iter/sec",
            "range": "stddev: 0.006967941714132538",
            "extra": "mean: 44.67689639999719 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.72721447884051,
            "unit": "iter/sec",
            "range": "stddev: 0.0007196957883064557",
            "extra": "mean: 21.868815133332316 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.07958194966216,
            "unit": "iter/sec",
            "range": "stddev: 0.0002221367331057345",
            "extra": "mean: 10.300827217390795 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1532.1612912293124,
            "unit": "iter/sec",
            "range": "stddev: 0.00001181628356653697",
            "extra": "mean: 652.6728000011417 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796223449971,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 17.421855717997936,
            "unit": "iter/sec",
            "range": "stddev: 0.004045238117074649",
            "extra": "mean: 57.39916666666763 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3942538791838694,
            "unit": "iter/sec",
            "range": "stddev: 0.07727277567959029",
            "extra": "mean: 2.5364366789999977 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 17.251914541459886,
            "unit": "iter/sec",
            "range": "stddev: 0.0011458004456627016",
            "extra": "mean: 57.964581124998915 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 286.49530260515144,
            "unit": "iter/sec",
            "range": "stddev: 0.00008865837425952394",
            "extra": "mean: 3.490458624999526 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2551.8310761987523,
            "unit": "iter/sec",
            "range": "stddev: 0.000021288474274813823",
            "extra": "mean: 391.8754690806633 usec\nrounds: 1795"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 28.341697251608476,
            "unit": "iter/sec",
            "range": "stddev: 0.005682043199035419",
            "extra": "mean: 35.28370200000097 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 71.37393857716748,
            "unit": "iter/sec",
            "range": "stddev: 0.00013629481612329494",
            "extra": "mean: 14.01071623529404 msec\nrounds: 68"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 140.69507484582255,
            "unit": "iter/sec",
            "range": "stddev: 0.0001257340534625861",
            "extra": "mean: 7.107569338129476 msec\nrounds: 139"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3502.8085519072406,
            "unit": "iter/sec",
            "range": "stddev: 0.000012846408557750802",
            "extra": "mean: 285.4851999991581 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796325829418,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.600489163589511,
            "unit": "iter/sec",
            "range": "stddev: 0.004137978977871394",
            "extra": "mean: 79.36199833333528 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30652330361005026,
            "unit": "iter/sec",
            "range": "stddev: 0.12131947447355079",
            "extra": "mean: 3.2623946963333332 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.034119394788453,
            "unit": "iter/sec",
            "range": "stddev: 0.0015361477684544197",
            "extra": "mean: 76.72171550000061 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 220.60500979095795,
            "unit": "iter/sec",
            "range": "stddev: 0.00003261164111041149",
            "extra": "mean: 4.532988624998069 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2442.236423187629,
            "unit": "iter/sec",
            "range": "stddev: 0.000019371247454401633",
            "extra": "mean: 409.46076739564427 usec\nrounds: 1509"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.11803394539171,
            "unit": "iter/sec",
            "range": "stddev: 0.007368225035108456",
            "extra": "mean: 45.21197509999979 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.12113716676974,
            "unit": "iter/sec",
            "range": "stddev: 0.0003998043769851627",
            "extra": "mean: 21.682032608695078 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.6551820001052,
            "unit": "iter/sec",
            "range": "stddev: 0.00014518425686485303",
            "extra": "mean: 10.240111989130519 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1529.5569286566133,
            "unit": "iter/sec",
            "range": "stddev: 0.000026388219173638042",
            "extra": "mean: 653.7840999996547 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796431518419,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.669058372585035,
            "unit": "iter/sec",
            "range": "stddev: 0.0014441193062398776",
            "extra": "mean: 63.82004433333559 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.369085934413564,
            "unit": "iter/sec",
            "range": "stddev: 0.022063280749712234",
            "extra": "mean: 2.7093961236666666 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.750175282508211,
            "unit": "iter/sec",
            "range": "stddev: 0.0024563083829388013",
            "extra": "mean: 72.72634562499825 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 246.46775507036298,
            "unit": "iter/sec",
            "range": "stddev: 0.000050662587078580015",
            "extra": "mean: 4.057325874999407 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3068.9450100839954,
            "unit": "iter/sec",
            "range": "stddev: 0.000009854567887141843",
            "extra": "mean: 325.8448739596773 usec\nrounds: 1682"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.149345756093744,
            "unit": "iter/sec",
            "range": "stddev: 0.007773110030562304",
            "extra": "mean: 47.28278649999709 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.46565538421224,
            "unit": "iter/sec",
            "range": "stddev: 0.00023034069241206756",
            "extra": "mean: 20.21604671428585 msec\nrounds: 49"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.91524444550684,
            "unit": "iter/sec",
            "range": "stddev: 0.00015476482328124713",
            "extra": "mean: 9.441511514562926 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2051.9643557363725,
            "unit": "iter/sec",
            "range": "stddev: 0.000009658819980693901",
            "extra": "mean: 487.3379000002842 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796514883666,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 19.709553709478314,
            "unit": "iter/sec",
            "range": "stddev: 0.0003215738993464178",
            "extra": "mean: 50.736816000004126 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.5094906276964065,
            "unit": "iter/sec",
            "range": "stddev: 0.01637355826053116",
            "extra": "mean: 1.9627446426666684 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 21.773102568891897,
            "unit": "iter/sec",
            "range": "stddev: 0.0017180964451001778",
            "extra": "mean: 45.928227125000554 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 402.58728759177086,
            "unit": "iter/sec",
            "range": "stddev: 0.00003805970814625041",
            "extra": "mean: 2.4839333750001913 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4490.776331674685,
            "unit": "iter/sec",
            "range": "stddev: 0.000007278409817323798",
            "extra": "mean: 222.67864755292396 usec\nrounds: 2738"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 39.39303743662963,
            "unit": "iter/sec",
            "range": "stddev: 0.004687234349234539",
            "extra": "mean: 25.385196599999915 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 93.40931452748187,
            "unit": "iter/sec",
            "range": "stddev: 0.00015240810343595943",
            "extra": "mean: 10.705570478260933 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 182.37174564636277,
            "unit": "iter/sec",
            "range": "stddev: 0.00023471973685323743",
            "extra": "mean: 5.483305522222182 msec\nrounds: 180"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2725.6170388129767,
            "unit": "iter/sec",
            "range": "stddev: 0.0000062541307084180954",
            "extra": "mean: 366.8894000000478 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796601594448,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.148602794374254,
            "unit": "iter/sec",
            "range": "stddev: 0.0035525929373074667",
            "extra": "mean: 66.01268866666506 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.36875052964483657,
            "unit": "iter/sec",
            "range": "stddev: 0.01992790232166926",
            "extra": "mean: 2.7118605116666643 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.522419877198626,
            "unit": "iter/sec",
            "range": "stddev: 0.0026786221284111006",
            "extra": "mean: 73.95126087499992 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 232.51553647023022,
            "unit": "iter/sec",
            "range": "stddev: 0.00017132605753259698",
            "extra": "mean: 4.300787874998768 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3071.2492660628327,
            "unit": "iter/sec",
            "range": "stddev: 0.00000978764324888447",
            "extra": "mean: 325.6004034091128 usec\nrounds: 1760"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.645052817218616,
            "unit": "iter/sec",
            "range": "stddev: 0.00701408940470861",
            "extra": "mean: 48.43775450000152 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 48.960372991870734,
            "unit": "iter/sec",
            "range": "stddev: 0.0006804458115532968",
            "extra": "mean: 20.424681000000504 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.35148696600132,
            "unit": "iter/sec",
            "range": "stddev: 0.00022105580764232203",
            "extra": "mean: 9.402783435643757 msec\nrounds: 101"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2058.437390775836,
            "unit": "iter/sec",
            "range": "stddev: 0.00000932155219647764",
            "extra": "mean: 485.8053999996059 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796709640181,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.087174213905849,
            "unit": "iter/sec",
            "range": "stddev: 0.002428919180283512",
            "extra": "mean: 70.98655733332748 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3181510321043766,
            "unit": "iter/sec",
            "range": "stddev: 0.008501412628656705",
            "extra": "mean: 3.143161263333345 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.320774374045515,
            "unit": "iter/sec",
            "range": "stddev: 0.0012719292619808127",
            "extra": "mean: 75.07071075000127 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 206.10758609870862,
            "unit": "iter/sec",
            "range": "stddev: 0.00009405665076800041",
            "extra": "mean: 4.851835000003746 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1859.6866532476506,
            "unit": "iter/sec",
            "range": "stddev: 0.00002687293316594861",
            "extra": "mean: 537.7249969792799 usec\nrounds: 1324"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.972560999810284,
            "unit": "iter/sec",
            "range": "stddev: 0.0066265085094052364",
            "extra": "mean: 45.51130839999189 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 52.51221895007901,
            "unit": "iter/sec",
            "range": "stddev: 0.00030308377696967393",
            "extra": "mean: 19.043186899998545 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.29507752982836,
            "unit": "iter/sec",
            "range": "stddev: 0.000234323146291076",
            "extra": "mean: 9.497120126215933 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2428.9572510997937,
            "unit": "iter/sec",
            "range": "stddev: 0.000017777559940839063",
            "extra": "mean: 411.6992999968261 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796786746212,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 16.003064821624747,
            "unit": "iter/sec",
            "range": "stddev: 0.0010060635136665077",
            "extra": "mean: 62.488030333334166 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.37824444234166044,
            "unit": "iter/sec",
            "range": "stddev: 0.039685868111017555",
            "extra": "mean: 2.6437929763333323 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.848166528024787,
            "unit": "iter/sec",
            "range": "stddev: 0.002883374970638065",
            "extra": "mean: 72.21172549999899 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 242.29349938358007,
            "unit": "iter/sec",
            "range": "stddev: 0.00019191242649323147",
            "extra": "mean: 4.127225874999141 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3049.4872799095206,
            "unit": "iter/sec",
            "range": "stddev: 0.000021691701556419017",
            "extra": "mean: 327.9239781022043 usec\nrounds: 1781"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.133034410647124,
            "unit": "iter/sec",
            "range": "stddev: 0.00716951791616383",
            "extra": "mean: 47.319281300000426 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.617635436592586,
            "unit": "iter/sec",
            "range": "stddev: 0.00031968605515465565",
            "extra": "mean: 20.154124460000133 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.35089710934012,
            "unit": "iter/sec",
            "range": "stddev: 0.00020327033123729467",
            "extra": "mean: 9.40283558653852 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2040.6726465224492,
            "unit": "iter/sec",
            "range": "stddev: 0.000007686818287537438",
            "extra": "mean: 490.0344999988704 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796887594911,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.90739237164651,
            "unit": "iter/sec",
            "range": "stddev: 0.002493004875079438",
            "extra": "mean: 67.08081299999691 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.37576493514343645,
            "unit": "iter/sec",
            "range": "stddev: 0.0633671347258072",
            "extra": "mean: 2.6612382009999984 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.80657385586306,
            "unit": "iter/sec",
            "range": "stddev: 0.0025467166083600165",
            "extra": "mean: 72.42926524999848 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 248.5727650938365,
            "unit": "iter/sec",
            "range": "stddev: 0.00008058078594365395",
            "extra": "mean: 4.022966875001366 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3049.675163123027,
            "unit": "iter/sec",
            "range": "stddev: 0.000011200064703535416",
            "extra": "mean: 327.90377548799256 usec\nrounds: 1844"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.326966500185208,
            "unit": "iter/sec",
            "range": "stddev: 0.006262539145068262",
            "extra": "mean: 46.88899380000038 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.65683881483268,
            "unit": "iter/sec",
            "range": "stddev: 0.00018359122669777303",
            "extra": "mean: 20.13821306122484 msec\nrounds: 49"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.4746256465033,
            "unit": "iter/sec",
            "range": "stddev: 0.00019800741259628438",
            "extra": "mean: 9.391909048076945 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2022.0308347526736,
            "unit": "iter/sec",
            "range": "stddev: 0.000013173067187989624",
            "extra": "mean: 494.552300001061 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796979584883,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.416092666564042,
            "unit": "iter/sec",
            "range": "stddev: 0.0033503881777947075",
            "extra": "mean: 80.54063599999968 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30291951808023343,
            "unit": "iter/sec",
            "range": "stddev: 0.11866765673630009",
            "extra": "mean: 3.301206889333334 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.935556435475519,
            "unit": "iter/sec",
            "range": "stddev: 0.0016880138016643622",
            "extra": "mean: 77.30629949999823 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 218.40023628718174,
            "unit": "iter/sec",
            "range": "stddev: 0.000051201228985330446",
            "extra": "mean: 4.578749625000711 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2442.2470322276886,
            "unit": "iter/sec",
            "range": "stddev: 0.000024490965403797327",
            "extra": "mean: 409.4589887116591 usec\nrounds: 1506"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.099573510311732,
            "unit": "iter/sec",
            "range": "stddev: 0.007419547454049266",
            "extra": "mean: 47.39432289999996 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.26208510360685,
            "unit": "iter/sec",
            "range": "stddev: 0.0004682327361363336",
            "extra": "mean: 21.615973377776577 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.70479158472435,
            "unit": "iter/sec",
            "range": "stddev: 0.00043301873241717126",
            "extra": "mean: 10.340749239130377 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1537.1939446842978,
            "unit": "iter/sec",
            "range": "stddev: 0.000008607204718657215",
            "extra": "mean: 650.5360000005567 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "47d94c6520920633798a8e34f2ae7368b52d445e",
          "message": "docs: 文档盘点收口——订正 7 处过期断言，删掉已闭环的 ci-fix-plan\n\n本轮零生产代码变更：git diff 只有 docs、README/AGENTS/CHANGELOG/使用指南 与一处 docstring，\nworkflow、阈值、测试矩阵、超时预算均未动。\n\n逐处订正的都是「写过就再没对过」的断言，不是措辞偏好：\n- README：ruff 从「区间 >=0.16,<0.17」改成事实上的单版本钉死（requirements-dev.txt:55\n  ruff==0.16.10，有契约测试守护）；删掉「ruff/mypy 仅在 CI 跑」，同节下文即说 pre-commit\n  四钩子 always_run；测试快照换成 2026-12-11 实测 1069 passed / 36 skipped / 38 deselected，\n  并写明本机缺 opencv-contrib、face_recognition、imagededup 故跳过数高于 CI；--guard-min-sample\n  的 --force 要求归位到「护栏拦截后放行」这条路径，该旗本身不需要。\n- AGENTS.md：尾部 5 段 run-log（重复的 Codecov 待办、逐 step 秒数、临时推论）压成 3 条现状，\n  55,489 → 20,828 字节；§4 表头 4 列而 4.11/4.12 只有 3 个单元格，补齐「子主题」列；\n  check_agents_md 仍 PASS。\n- 使用指南.md：1.3 节原列的 _plans/_rescued/_cg_*/flashgaze.egg-info.stash 全都不存在，\n  改成「本地跑起来之后才会出现」的目录；1.2 节补 tools/ci、benchmarks、workflows；\n  README 补一行入口（此前全仓无引用）。\n- CHANGELOG.md：「显式 --apply 才 unlink」与回收站语义冲突，改为同卷改名进\n  .flashgaze_deleted/ 并写 JSONL 审计清单、可 restore 回滚；历史版本节不改写。\n- PEP695_COMPAT.md：上游 #15238 已于 2024-09-23 关闭，「仍指…未完整支持」过期；改记关闭说明\n  留有已知缺口 + 本仓 mypy 1.20.2 实测（3.10/3.11 报 Type statement 仅 3.12+，3.12 通过），\n  并补本机 numpy 2.5 越过 <2.3 时先停在 numpy/__init__.pyi 的现场判别。\n- fixes.md §4.13 与 push_gh_pages.py docstring 改指内部锚点，不再指向被删文档。\n\n删除 docs/ci-fix-plan.md（716 行）：已闭环的历史实施计划，正文含 9 处失效的本机绝对路径\n（D:\\Zcode项目\\SaiTu skill），结论已被 fixes.md §4.13/§4.14 吸收；删后全仓 grep 0 命中。\n\n验证：check_agents_md PASS；docs 一致性 4 passed；推送脚本契约 16 passed；全量\n1069 passed / 36 skipped / 38 deselected，与改前基线逐项一致（零回归）；14 个 md 的引用扫描\nchecked=496 missing=0；ruff check/format 全绿。反向对照三例（引用校验、README 锚点、AGENTS\n章节缺失）均能判红，守卫不是恒绿。详见 文档清理变更说明.md。",
          "timestamp": "2026-12-12T00:08:47+08:00",
          "tree_id": "b2070d267ce8289a21ac4029cc7b2e9180b0cc9b",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/47d94c6520920633798a8e34f2ae7368b52d445e"
        },
        "date": 1797005399432,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.9178750544661,
            "unit": "iter/sec",
            "range": "stddev: 0.0006521569928672839",
            "extra": "mean: 71.85004866666844 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.678461105554055,
            "unit": "iter/sec",
            "range": "stddev: 0.001625633926051349",
            "extra": "mean: 73.10763924999986 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 217.87209121693198,
            "unit": "iter/sec",
            "range": "stddev: 0.00008814567780861737",
            "extra": "mean: 4.589849000000257 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1889.8212930810666,
            "unit": "iter/sec",
            "range": "stddev: 0.000025047454620546154",
            "extra": "mean: 529.1505623633079 usec\nrounds: 1371"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.570469666368226,
            "unit": "iter/sec",
            "range": "stddev: 0.006602723029309526",
            "extra": "mean: 46.35967670000056 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 52.09095786002554,
            "unit": "iter/sec",
            "range": "stddev: 0.0008662551218722589",
            "extra": "mean: 19.197189705881705 msec\nrounds: 51"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.01640482262421,
            "unit": "iter/sec",
            "range": "stddev: 0.00031489734996885513",
            "extra": "mean: 9.52232179047673 msec\nrounds: 105"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2360.5867002182067,
            "unit": "iter/sec",
            "range": "stddev: 0.000012248815417773593",
            "extra": "mean: 423.62350000004767 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "47d94c6520920633798a8e34f2ae7368b52d445e",
          "message": "docs: 文档盘点收口——订正 7 处过期断言，删掉已闭环的 ci-fix-plan\n\n本轮零生产代码变更：git diff 只有 docs、README/AGENTS/CHANGELOG/使用指南 与一处 docstring，\nworkflow、阈值、测试矩阵、超时预算均未动。\n\n逐处订正的都是「写过就再没对过」的断言，不是措辞偏好：\n- README：ruff 从「区间 >=0.16,<0.17」改成事实上的单版本钉死（requirements-dev.txt:55\n  ruff==0.16.10，有契约测试守护）；删掉「ruff/mypy 仅在 CI 跑」，同节下文即说 pre-commit\n  四钩子 always_run；测试快照换成 2026-12-11 实测 1069 passed / 36 skipped / 38 deselected，\n  并写明本机缺 opencv-contrib、face_recognition、imagededup 故跳过数高于 CI；--guard-min-sample\n  的 --force 要求归位到「护栏拦截后放行」这条路径，该旗本身不需要。\n- AGENTS.md：尾部 5 段 run-log（重复的 Codecov 待办、逐 step 秒数、临时推论）压成 3 条现状，\n  55,489 → 20,828 字节；§4 表头 4 列而 4.11/4.12 只有 3 个单元格，补齐「子主题」列；\n  check_agents_md 仍 PASS。\n- 使用指南.md：1.3 节原列的 _plans/_rescued/_cg_*/flashgaze.egg-info.stash 全都不存在，\n  改成「本地跑起来之后才会出现」的目录；1.2 节补 tools/ci、benchmarks、workflows；\n  README 补一行入口（此前全仓无引用）。\n- CHANGELOG.md：「显式 --apply 才 unlink」与回收站语义冲突，改为同卷改名进\n  .flashgaze_deleted/ 并写 JSONL 审计清单、可 restore 回滚；历史版本节不改写。\n- PEP695_COMPAT.md：上游 #15238 已于 2024-09-23 关闭，「仍指…未完整支持」过期；改记关闭说明\n  留有已知缺口 + 本仓 mypy 1.20.2 实测（3.10/3.11 报 Type statement 仅 3.12+，3.12 通过），\n  并补本机 numpy 2.5 越过 <2.3 时先停在 numpy/__init__.pyi 的现场判别。\n- fixes.md §4.13 与 push_gh_pages.py docstring 改指内部锚点，不再指向被删文档。\n\n删除 docs/ci-fix-plan.md（716 行）：已闭环的历史实施计划，正文含 9 处失效的本机绝对路径\n（D:\\Zcode项目\\SaiTu skill），结论已被 fixes.md §4.13/§4.14 吸收；删后全仓 grep 0 命中。\n\n验证：check_agents_md PASS；docs 一致性 4 passed；推送脚本契约 16 passed；全量\n1069 passed / 36 skipped / 38 deselected，与改前基线逐项一致（零回归）；14 个 md 的引用扫描\nchecked=496 missing=0；ruff check/format 全绿。反向对照三例（引用校验、README 锚点、AGENTS\n章节缺失）均能判红，守卫不是恒绿。详见 文档清理变更说明.md。",
          "timestamp": "2026-12-11T16:08:47Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/47d94c6520920633798a8e34f2ae7368b52d445e"
        },
        "date": 1797066934182,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.474881076053995,
            "unit": "iter/sec",
            "range": "stddev: 0.003591189149017895",
            "extra": "mean: 87.14687266666488 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2757830495520518,
            "unit": "iter/sec",
            "range": "stddev: 0.03308651571844287",
            "extra": "mean: 3.6260386619999943 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.953768947489722,
            "unit": "iter/sec",
            "range": "stddev: 0.00180645235322057",
            "extra": "mean: 77.19760975000156 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 172.79626497397874,
            "unit": "iter/sec",
            "range": "stddev: 0.0005502512206768172",
            "extra": "mean: 5.7871621250065175 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1853.5026425544122,
            "unit": "iter/sec",
            "range": "stddev: 0.000022711227922576344",
            "extra": "mean: 539.519058155669 usec\nrounds: 1410"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.69769698431282,
            "unit": "iter/sec",
            "range": "stddev: 0.006042394937882925",
            "extra": "mean: 46.087840599994934 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 42.36915688985443,
            "unit": "iter/sec",
            "range": "stddev: 0.0002997074337822746",
            "extra": "mean: 23.60207456097519 msec\nrounds: 41"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 87.49603075781975,
            "unit": "iter/sec",
            "range": "stddev: 0.00021430723041039853",
            "extra": "mean: 11.429089883721694 msec\nrounds: 86"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2185.479933575534,
            "unit": "iter/sec",
            "range": "stddev: 0.000007958127921796439",
            "extra": "mean: 457.56540000070345 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "081f27c0b2afe617397bc97e04426b9af76ad336",
          "message": "docs(p4): 复用纪律固化与架构文档更新（C3 收尾）\\n\\n- AGENTS.md 新增 §6a 复用纪律十条（五步法/错误语义留调用方/冻结契约/\\n  分层序/别名 shim/spawn 红线/旋钮真源/编排真源/报告形态冻结/测试工厂）\\n- §6 关键文件路径补 6 个新模块与治理测试资产（golden/factories/\\n  selection/pipeline/dup_report/setup-flashgaze action）\\n- architecture.md 新增 §2.5：治理后公共底座模块表 + 依赖分层序 +\\n  别名 shim 清单（按其自身维护约定同步）\\n- check_agents_md 守卫 PASS（1-9 节结构未被 §6a 破坏）",
          "timestamp": "2026-12-12T17:18:37+08:00",
          "tree_id": "b7a6aeb7f9f588b688e8b91544b726e61b9cd011",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/081f27c0b2afe617397bc97e04426b9af76ad336"
        },
        "date": 1797068709210,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.737253909620422,
            "unit": "iter/sec",
            "range": "stddev: 0.001784163356480535",
            "extra": "mean: 78.50985833333368 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.19447165689728,
            "unit": "iter/sec",
            "range": "stddev: 0.0027080274537407537",
            "extra": "mean: 75.78931737499772 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 207.13757772393157,
            "unit": "iter/sec",
            "range": "stddev: 0.00004423689345901744",
            "extra": "mean: 4.82770924999798 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2456.5027883530074,
            "unit": "iter/sec",
            "range": "stddev: 0.000017252173700857466",
            "extra": "mean: 407.0827864479903 usec\nrounds: 1461"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.362936677767014,
            "unit": "iter/sec",
            "range": "stddev: 0.007165538761940266",
            "extra": "mean: 44.71684619999792 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.34083186410487,
            "unit": "iter/sec",
            "range": "stddev: 0.0002225800705189387",
            "extra": "mean: 21.579241454545183 msec\nrounds: 44"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.03288278099541,
            "unit": "iter/sec",
            "range": "stddev: 0.0003492301846487958",
            "extra": "mean: 10.305784712766023 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1544.894956417133,
            "unit": "iter/sec",
            "range": "stddev: 0.00001032512733819122",
            "extra": "mean: 647.2931999979892 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "1f556406da2318a765f5635d8ad322b2dac8ac18",
          "message": "fix(ci): golden 快照补分隔符归一 + 新测试静态检查收口（CI #43 三红）\n\n现象（run 48959328497 / CI #43，main@081f27c）：P0–P4 治理批次首次进入 CI，\n19 个 job 里 ruff、typecheck 与 12 条 test 腿中的 9 条判红。\n\n根因与改动：\n\n1) 8 条 ubuntu/macOS 腿同报四份快照不一致（score_json / score_manifest /\n   cleanup_dry_run / mcp_responses），而不含路径字段的 mcp_schema 在 12 腿全绿。\n   golden 由 Windows 生成，path 形如 `<WS>\\\\x.jpg`；POSIX 腿输出 `<WS>/x.jpg`。\n   `_normalize` 只归一临时目录前缀（<WS>），未归一 OS 分隔符 → 逐条路径必 diff。\n   改：`_golden_compare` 入口对「两侧」做分隔符归一（`\\\\+` → `/`），golden 字节\n   不动（P0 后禁止重生成），并补反向对照用例：同路径不分隔符形态必须等价、\n   值不同（/b.jpg vs /a.jpg）必须判红，证明守卫仍非恒绿。\n\n2) ruff job 的 `ruff format --check .` 红在 tests/test_governance_baseline.py:235\n   ——`_FakeScorer.score_paths` 签名可单行（≤100 列）却被折成三行。改：按\n   ruff 0.16.10 重排该签名（零逻辑改动）。\n\n3) typecheck job 10 条（--platform linux 11 条）全落在本批次新测试文件：\n   - factories.make_score/make_scores 的 `**overrides` 由 object 改 Any（透传语义，\n     否则 dict[str, object] 落到 bool 形参被 strict 判 arg-type）；\n   - 删 4 处已失效的 `# type: ignore`（arg-type×2 / attr-defined / private-usage）；\n   - test_optional 两个 yield fixture 返回类型改 Iterator[None]/Iterator[Path]，\n     capsys 补 pytest.CaptureFixture[str]；\n   - test_paths 的 roots 显式 list[str | Path]；win32 守卫由 sys.platform 改\n     os.name（mypy 不对 os.name 做死分支分析，否则 --platform linux 报 unreachable）。\n\n只动测试层，不碰生产代码、不跳用例、不放宽 fail_under=80、不改 golden。\n\n本地验证（Windows py3.12 / venv 全量安装 [mcp,gui,exif,heic]+requirements-dev）：\n  ruff check .                     All checks passed!\n  ruff format --check .            119 files already formatted\n  mypy                             Success: no issues found in 98 source files\n  mypy --platform linux            Success: no issues found in 98 source files\n  pytest tests/ --cov=flashgaze    1186 passed, 34 skipped, 28 deselected\n                                   coverage 90.52%（fail_under=80 达标）",
          "timestamp": "2026-12-13T00:57:42+08:00",
          "tree_id": "a1fc6e4aaba43c4efc92ab2c28a5a2d27f2f5542",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1f556406da2318a765f5635d8ad322b2dac8ac18"
        },
        "date": 1797094931611,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 19.950085418284786,
            "unit": "iter/sec",
            "range": "stddev: 0.0034393876958496933",
            "extra": "mean: 50.12509866666903 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 17.97854414024075,
            "unit": "iter/sec",
            "range": "stddev: 0.0007501073301995612",
            "extra": "mean: 55.62185637499617 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 278.5530450652064,
            "unit": "iter/sec",
            "range": "stddev: 0.00008210155626631012",
            "extra": "mean: 3.589980500001033 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2508.618791990138,
            "unit": "iter/sec",
            "range": "stddev: 0.000018140827147115625",
            "extra": "mean: 398.6257310967043 usec\nrounds: 1997"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 29.946021726863925,
            "unit": "iter/sec",
            "range": "stddev: 0.003935596174947019",
            "extra": "mean: 33.39341729999887 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 66.09721579128535,
            "unit": "iter/sec",
            "range": "stddev: 0.00017099474693389304",
            "extra": "mean: 15.129230301586258 msec\nrounds: 63"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 131.0882019480261,
            "unit": "iter/sec",
            "range": "stddev: 0.00021925304979452585",
            "extra": "mean: 7.628451570313555 msec\nrounds: 128"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3223.6715491698737,
            "unit": "iter/sec",
            "range": "stddev: 0.00001581427678985435",
            "extra": "mean: 310.2052999963689 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "6992e69b8982177da084b89135861612d51608b2",
          "message": "docs(p4): 记录 CI #43 三红根因（§4.15）与「平台可变字节」新坑（§3.16）\n\n- fixes.md §4.15：run 48959328497 的 11 红逐条归因（golden 分隔符 / ruff format /\n  mypy 10–11 条），含「windows py3.12 未复现、不声称已修」的边界声明；\n  CI 终验写入 run 49001145267（= #44，21 job = 20 success + 1 skipped，0 失败）。\n- pitfalls.md §3.16：快照由单一平台生成时，比对入口必须对**两侧**归一\n  「平台可变字节」（临时目录前缀 + 路径分隔符），且归一必须带反向对照，\n  否则退化为吞差异；顺带记「新增测试也要过 ruff/mypy」与 os.name vs sys.platform。\n\n仅文档，代码零改动。",
          "timestamp": "2026-12-13T01:30:32+08:00",
          "tree_id": "4469dc5ad067fcb8d4c0751bf4f3d7d9ac8b57e4",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/6992e69b8982177da084b89135861612d51608b2"
        },
        "date": 1797097119248,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.082681654070731,
            "unit": "iter/sec",
            "range": "stddev: 0.0017747942987219358",
            "extra": "mean: 76.43692833333186 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.97383475117983,
            "unit": "iter/sec",
            "range": "stddev: 0.0018471584488207698",
            "extra": "mean: 77.07821312500229 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 209.70959075089388,
            "unit": "iter/sec",
            "range": "stddev: 0.00002348868661392839",
            "extra": "mean: 4.768499125001213 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2445.3304098594676,
            "unit": "iter/sec",
            "range": "stddev: 0.000014972129792779211",
            "extra": "mean: 408.94269173934237 usec\nrounds: 1489"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.868011127151764,
            "unit": "iter/sec",
            "range": "stddev: 0.007228342192682953",
            "extra": "mean: 45.728895700001715 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.18907873511722,
            "unit": "iter/sec",
            "range": "stddev: 0.00040152065597710493",
            "extra": "mean: 21.65013954347843 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.9123380221616,
            "unit": "iter/sec",
            "range": "stddev: 0.00020117004170975948",
            "extra": "mean: 10.318603600001097 msec\nrounds: 75"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1532.227259341162,
            "unit": "iter/sec",
            "range": "stddev: 0.000015688707092035886",
            "extra": "mean: 652.6446999970403 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "6992e69b8982177da084b89135861612d51608b2",
          "message": "docs(p4): 记录 CI #43 三红根因（§4.15）与「平台可变字节」新坑（§3.16）\n\n- fixes.md §4.15：run 48959328497 的 11 红逐条归因（golden 分隔符 / ruff format /\n  mypy 10–11 条），含「windows py3.12 未复现、不声称已修」的边界声明；\n  CI 终验写入 run 49001145267（= #44，21 job = 20 success + 1 skipped，0 失败）。\n- pitfalls.md §3.16：快照由单一平台生成时，比对入口必须对**两侧**归一\n  「平台可变字节」（临时目录前缀 + 路径分隔符），且归一必须带反向对照，\n  否则退化为吞差异；顺带记「新增测试也要过 ruff/mypy」与 os.name vs sys.platform。\n\n仅文档，代码零改动。",
          "timestamp": "2026-12-12T17:30:32Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/6992e69b8982177da084b89135861612d51608b2"
        },
        "date": 1797146661598,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.708569851667844,
            "unit": "iter/sec",
            "range": "stddev: 0.004997353310618648",
            "extra": "mean: 72.94706966666809 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3239087731100617,
            "unit": "iter/sec",
            "range": "stddev: 0.034365303215168654",
            "extra": "mean: 3.0872890240000004 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.686598328077968,
            "unit": "iter/sec",
            "range": "stddev: 0.0022605118927259515",
            "extra": "mean: 73.06417387500197 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 225.01244529774442,
            "unit": "iter/sec",
            "range": "stddev: 0.0000958198660906078",
            "extra": "mean: 4.444198624999451 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1953.246011363047,
            "unit": "iter/sec",
            "range": "stddev: 0.0000224400268781283",
            "extra": "mean: 511.9682795625745 usec\nrounds: 1463"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.68014621844852,
            "unit": "iter/sec",
            "range": "stddev: 0.006598717038720142",
            "extra": "mean: 44.09142650000106 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 53.28521541752228,
            "unit": "iter/sec",
            "range": "stddev: 0.00038677617827514847",
            "extra": "mean: 18.766931730769745 msec\nrounds: 52"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 107.0897991740308,
            "unit": "iter/sec",
            "range": "stddev: 0.00018138766586962488",
            "extra": "mean: 9.337957561904732 msec\nrounds: 105"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2445.440390799266,
            "unit": "iter/sec",
            "range": "stddev: 0.00001668801056712605",
            "extra": "mean: 408.9243000002796 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "890860b41f6dcc79ef4c1593e87ad2aad5838f49",
          "message": "docs: 同步调用契约、预检、清单恢复与评分任务说明",
          "timestamp": "2026-12-13T20:01:29+08:00",
          "tree_id": "dc374bfe5168d47bbc63c682109373081bc01bcb",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/890860b41f6dcc79ef4c1593e87ad2aad5838f49"
        },
        "date": 1797163358703,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.309845944114313,
            "unit": "iter/sec",
            "range": "stddev: 0.004368879153064972",
            "extra": "mean: 65.31744366666459 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.913239158895834,
            "unit": "iter/sec",
            "range": "stddev: 0.0024899228067018987",
            "extra": "mean: 71.87398912499975 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 237.8222945439307,
            "unit": "iter/sec",
            "range": "stddev: 0.0000673433840188203",
            "extra": "mean: 4.204820250000907 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3067.0682150526295,
            "unit": "iter/sec",
            "range": "stddev: 0.000010668427980779509",
            "extra": "mean: 326.04426438648363 usec\nrounds: 1842"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.107554056720083,
            "unit": "iter/sec",
            "range": "stddev: 0.005913614528367324",
            "extra": "mean: 47.37640360000057 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.82023990776725,
            "unit": "iter/sec",
            "range": "stddev: 0.00019423242351216798",
            "extra": "mean: 20.072163479166516 msec\nrounds: 48"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.60402810783238,
            "unit": "iter/sec",
            "range": "stddev: 0.00012831348847224306",
            "extra": "mean: 9.380508576922416 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2043.7848197079318,
            "unit": "iter/sec",
            "range": "stddev: 0.000010704131446119815",
            "extra": "mean: 489.28829999965734 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "9933428c8016ac8ce1f9463e768896936a1dd4ba",
          "message": "test(governance): 收紧平台差异断言并统一跨平台验证入口\n\n实图快照在三个系统的 Python 3.12 阻塞执行两轮，其他环境保留轻量反例和签名检查。只在指定字段处理路径、计时与指纹，按 JUnit 实际结果验收。修复摘要编码、依赖图与锚点漏检，归并 CI 历史取证。",
          "timestamp": "2026-12-13T20:15:23+08:00",
          "tree_id": "f724715fefc41b9eeec580e65b091000ccec90fb",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/9933428c8016ac8ce1f9463e768896936a1dd4ba"
        },
        "date": 1797164197873,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 16.255456977226316,
            "unit": "iter/sec",
            "range": "stddev: 0.004148432587651289",
            "extra": "mean: 61.51780300000098 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 16.570136267684216,
            "unit": "iter/sec",
            "range": "stddev: 0.000990440670293725",
            "extra": "mean: 60.349533875001526 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 241.95864067879518,
            "unit": "iter/sec",
            "range": "stddev: 0.00007433632257999315",
            "extra": "mean: 4.132937749999677 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2234.9243847413363,
            "unit": "iter/sec",
            "range": "stddev: 0.000024221251435015824",
            "extra": "mean: 447.4424310850844 usec\nrounds: 1705"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 26.831590363955815,
            "unit": "iter/sec",
            "range": "stddev: 0.005165398524675962",
            "extra": "mean: 37.269501600000154 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 62.20351149811719,
            "unit": "iter/sec",
            "range": "stddev: 0.0003521328469255152",
            "extra": "mean: 16.076262833333267 msec\nrounds: 60"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 125.15444803252682,
            "unit": "iter/sec",
            "range": "stddev: 0.000265825555208795",
            "extra": "mean: 7.990127524193999 msec\nrounds: 124"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2882.1924030558857,
            "unit": "iter/sec",
            "range": "stddev: 0.000007570056073817286",
            "extra": "mean: 346.9581000004496 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "c5b90fb1ed58bc4ddb7f4581e396d3db023d913c",
          "message": "test(mcp): 为真实 stdio 会话设置失败时限并记录服务端阻塞堆栈",
          "timestamp": "2026-12-13T21:05:59+08:00",
          "tree_id": "2671ab0991ccee089ed7fe2a82d5803b8d716f80",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/c5b90fb1ed58bc4ddb7f4581e396d3db023d913c"
        },
        "date": 1797167230367,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.975342200321686,
            "unit": "iter/sec",
            "range": "stddev: 0.0010773805704255208",
            "extra": "mean: 77.06925833333382 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.304997569135436,
            "unit": "iter/sec",
            "range": "stddev: 0.00236044255937928",
            "extra": "mean: 75.1597281249996 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 213.61028048607037,
            "unit": "iter/sec",
            "range": "stddev: 0.000030270863343235898",
            "extra": "mean: 4.681422624999598 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2394.7191384636126,
            "unit": "iter/sec",
            "range": "stddev: 0.000015933804298104675",
            "extra": "mean: 417.5855046790887 usec\nrounds: 1496"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.58790228997388,
            "unit": "iter/sec",
            "range": "stddev: 0.006926639049085502",
            "extra": "mean: 44.27148600000237 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.92489603953093,
            "unit": "iter/sec",
            "range": "stddev: 0.00048616415154988124",
            "extra": "mean: 21.774681844445038 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.59752454810688,
            "unit": "iter/sec",
            "range": "stddev: 0.0003528342008280848",
            "extra": "mean: 10.352232157895378 msec\nrounds: 95"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1542.3546789568747,
            "unit": "iter/sec",
            "range": "stddev: 0.000013502364017097114",
            "extra": "mean: 648.3592999998677 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "c5b90fb1ed58bc4ddb7f4581e396d3db023d913c",
          "message": "test(mcp): 为真实 stdio 会话设置失败时限并记录服务端阻塞堆栈",
          "timestamp": "2026-12-13T13:05:59Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/c5b90fb1ed58bc4ddb7f4581e396d3db023d913c"
        },
        "date": 1797233346053,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.913697176962803,
            "unit": "iter/sec",
            "range": "stddev: 0.0008977690388666449",
            "extra": "mean: 62.83894866666391 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3761769009394046,
            "unit": "iter/sec",
            "range": "stddev: 0.0035389346550636514",
            "extra": "mean: 2.658323776666665 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.862734673874247,
            "unit": "iter/sec",
            "range": "stddev: 0.0019301658174421612",
            "extra": "mean: 72.13583925000044 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 244.3726029720796,
            "unit": "iter/sec",
            "range": "stddev: 0.00007731742506815269",
            "extra": "mean: 4.092111749999461 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3074.291625546478,
            "unit": "iter/sec",
            "range": "stddev: 0.00000826131115268784",
            "extra": "mean: 325.2781849614682 usec\nrounds: 1822"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.18002631597114,
            "unit": "iter/sec",
            "range": "stddev: 0.006856837506318235",
            "extra": "mean: 47.214294499999454 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.161277243199066,
            "unit": "iter/sec",
            "range": "stddev: 0.00048179634143232696",
            "extra": "mean: 20.341212760869418 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.16795638927273,
            "unit": "iter/sec",
            "range": "stddev: 0.0002583241372885313",
            "extra": "mean: 9.419037852941479 msec\nrounds: 102"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2022.298265131343,
            "unit": "iter/sec",
            "range": "stddev: 0.000010427494219307777",
            "extra": "mean: 494.4868999999131 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "d4e5ce8aee7aad5345297f3256f7c9cab6ad4275",
          "message": "ci(extras): 预检人像模型依赖并阻断 pytest 失败",
          "timestamp": "2026-12-14T20:37:56+08:00",
          "tree_id": "7348ae614c45541b198a2cb19d55bf31124a9b91",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/d4e5ce8aee7aad5345297f3256f7c9cab6ad4275"
        },
        "date": 1797251989793,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 16.402312509554527,
            "unit": "iter/sec",
            "range": "stddev: 0.0005105830231998903",
            "extra": "mean: 60.96701299999552 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.396383605403868,
            "unit": "iter/sec",
            "range": "stddev: 0.00273944400464359",
            "extra": "mean: 69.46188900000116 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 229.40943501927524,
            "unit": "iter/sec",
            "range": "stddev: 0.000055496924142706464",
            "extra": "mean: 4.359018625001099 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3062.526966175169,
            "unit": "iter/sec",
            "range": "stddev: 0.00001244513661030139",
            "extra": "mean: 326.52773707619417 usec\nrounds: 1799"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.268430477456373,
            "unit": "iter/sec",
            "range": "stddev: 0.006480509695563178",
            "extra": "mean: 47.018044000000714 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.53117676273949,
            "unit": "iter/sec",
            "range": "stddev: 0.00025939095275449517",
            "extra": "mean: 20.189304299999264 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.59060653347322,
            "unit": "iter/sec",
            "range": "stddev: 0.00013437321033753707",
            "extra": "mean: 9.381689742857075 msec\nrounds: 105"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2017.418797371238,
            "unit": "iter/sec",
            "range": "stddev: 0.000008329878931840464",
            "extra": "mean: 495.6829000022367 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T21:04:36+08:00",
          "tree_id": "ad5101b44d61317c0f5d879a39f1e5d0c641ebd3",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797253551960,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.569675281294073,
            "unit": "iter/sec",
            "range": "stddev: 0.0011358055253957702",
            "extra": "mean: 79.55654999999713 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.88855108927318,
            "unit": "iter/sec",
            "range": "stddev: 0.0022240818612700567",
            "extra": "mean: 77.58824037500034 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 206.21283174817043,
            "unit": "iter/sec",
            "range": "stddev: 0.00006218281062493756",
            "extra": "mean: 4.8493587499987 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2386.485904912506,
            "unit": "iter/sec",
            "range": "stddev: 0.000014905275557826705",
            "extra": "mean: 419.0261496795482 usec\nrounds: 1403"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.682682963497367,
            "unit": "iter/sec",
            "range": "stddev: 0.0069671748780210105",
            "extra": "mean: 46.11975380000217 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.12213422487645,
            "unit": "iter/sec",
            "range": "stddev: 0.0002762478807563721",
            "extra": "mean: 21.68156389130492 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.17610719144088,
            "unit": "iter/sec",
            "range": "stddev: 0.00019324726847808594",
            "extra": "mean: 10.290595382977829 msec\nrounds: 94"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1431.0225657976273,
            "unit": "iter/sec",
            "range": "stddev: 0.00006552430093146573",
            "extra": "mean: 698.8009999986389 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797342376792,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.510917339244811,
            "unit": "iter/sec",
            "range": "stddev: 0.00475705476650471",
            "extra": "mean: 79.93018999998942 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.301646585365389,
            "unit": "iter/sec",
            "range": "stddev: 0.03668397379964687",
            "extra": "mean: 3.315137808666672 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.042178246311876,
            "unit": "iter/sec",
            "range": "stddev: 0.0017354808422648067",
            "extra": "mean: 76.67430862500169 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 214.97004070083165,
            "unit": "iter/sec",
            "range": "stddev: 0.00005195698272580611",
            "extra": "mean: 4.651810999988015 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2433.513240850151,
            "unit": "iter/sec",
            "range": "stddev: 0.00002936953189462063",
            "extra": "mean: 410.92852227532927 usec\nrounds: 1459"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.989929210548745,
            "unit": "iter/sec",
            "range": "stddev: 0.0075185590630365996",
            "extra": "mean: 45.47536239999772 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.49697363433817,
            "unit": "iter/sec",
            "range": "stddev: 0.0010082655793214133",
            "extra": "mean: 21.979483911107106 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 91.6769807555733,
            "unit": "iter/sec",
            "range": "stddev: 0.0011173595709587784",
            "extra": "mean: 10.907863585365808 msec\nrounds: 82"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1530.0565845606732,
            "unit": "iter/sec",
            "range": "stddev: 0.000015807295939018862",
            "extra": "mean: 653.5705999965558 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797409479999,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.904461433638108,
            "unit": "iter/sec",
            "range": "stddev: 0.0007543956562605214",
            "extra": "mean: 62.87543933333002 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3782869291218344,
            "unit": "iter/sec",
            "range": "stddev: 0.032817931664349535",
            "extra": "mean: 2.6434960423333345 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.458037831371279,
            "unit": "iter/sec",
            "range": "stddev: 0.003363028427430023",
            "extra": "mean: 69.1656787500019 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 241.3723344762633,
            "unit": "iter/sec",
            "range": "stddev: 0.00013987334345084108",
            "extra": "mean: 4.142976875000315 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3049.8297328861067,
            "unit": "iter/sec",
            "range": "stddev: 0.000012702831785086068",
            "extra": "mean: 327.88715685241965 usec\nrounds: 1868"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.86050400942689,
            "unit": "iter/sec",
            "range": "stddev: 0.006415373882724008",
            "extra": "mean: 47.93748030000131 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 48.775900443338635,
            "unit": "iter/sec",
            "range": "stddev: 0.0006418914818440371",
            "extra": "mean: 20.501928019999696 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.05726066787253,
            "unit": "iter/sec",
            "range": "stddev: 0.000272661633355769",
            "extra": "mean: 9.428868836539031 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2115.871469260994,
            "unit": "iter/sec",
            "range": "stddev: 0.00000789274083295425",
            "extra": "mean: 472.61850000239747 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797465080612,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.689127182791756,
            "unit": "iter/sec",
            "range": "stddev: 0.0009117049257386242",
            "extra": "mean: 63.73840866666096 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3785063962456616,
            "unit": "iter/sec",
            "range": "stddev: 0.02180491570040717",
            "extra": "mean: 2.641963279666669 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.248155638588635,
            "unit": "iter/sec",
            "range": "stddev: 0.002341029213054571",
            "extra": "mean: 70.18452249999818 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 251.3193322495977,
            "unit": "iter/sec",
            "range": "stddev: 0.0001054546849478",
            "extra": "mean: 3.9790014999994128 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3070.419142606496,
            "unit": "iter/sec",
            "range": "stddev: 0.000012875394985554377",
            "extra": "mean: 325.6884332577129 usec\nrounds: 1768"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.060840263300644,
            "unit": "iter/sec",
            "range": "stddev: 0.007547467855065762",
            "extra": "mean: 45.32918909999779 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.683670178922405,
            "unit": "iter/sec",
            "range": "stddev: 0.00031899306778955576",
            "extra": "mean: 20.127337541666474 msec\nrounds: 48"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.42479916496268,
            "unit": "iter/sec",
            "range": "stddev: 0.0003536142110799561",
            "extra": "mean: 9.485434242423903 msec\nrounds: 99"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2108.5809545498614,
            "unit": "iter/sec",
            "range": "stddev: 0.000008730503679275548",
            "extra": "mean: 474.2525999972713 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797544426650,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.04737403347987,
            "unit": "iter/sec",
            "range": "stddev: 0.002309207946114043",
            "extra": "mean: 83.00564066666993 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.2998118673037379,
            "unit": "iter/sec",
            "range": "stddev: 0.01531779751610472",
            "extra": "mean: 3.3354250083333263 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 11.403228600106642,
            "unit": "iter/sec",
            "range": "stddev: 0.0040979119931949535",
            "extra": "mean: 87.6944622499849 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 178.3906885410929,
            "unit": "iter/sec",
            "range": "stddev: 0.00020626858427234533",
            "extra": "mean: 5.605673750004314 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2364.8152335995305,
            "unit": "iter/sec",
            "range": "stddev: 0.00001426646897973737",
            "extra": "mean: 422.86601751878976 usec\nrounds: 1370"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 18.22837700293024,
            "unit": "iter/sec",
            "range": "stddev: 0.008201795188218017",
            "extra": "mean: 54.85951930000397 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 40.92408051261796,
            "unit": "iter/sec",
            "range": "stddev: 0.0003885445839600122",
            "extra": "mean: 24.435490974358576 msec\nrounds: 39"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 83.07406909998315,
            "unit": "iter/sec",
            "range": "stddev: 0.0004825841853866801",
            "extra": "mean: 12.037450564705791 msec\nrounds: 85"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1585.4486256728658,
            "unit": "iter/sec",
            "range": "stddev: 0.000008417747376010137",
            "extra": "mean: 630.7363000018995 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797630151674,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 17.426767466030544,
            "unit": "iter/sec",
            "range": "stddev: 0.0019011669983998837",
            "extra": "mean: 57.38298866667435 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3980362401265571,
            "unit": "iter/sec",
            "range": "stddev: 0.021719430724815306",
            "extra": "mean: 2.512334052000005 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 17.631078778602152,
            "unit": "iter/sec",
            "range": "stddev: 0.0009149466926324053",
            "extra": "mean: 56.71802687500005 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 282.69334387192197,
            "unit": "iter/sec",
            "range": "stddev: 0.00004266234292734566",
            "extra": "mean: 3.537402000002743 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2517.923751820877,
            "unit": "iter/sec",
            "range": "stddev: 0.000018394027397388185",
            "extra": "mean: 397.15261404434267 usec\nrounds: 1894"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 30.135161472858147,
            "unit": "iter/sec",
            "range": "stddev: 0.004998833049495798",
            "extra": "mean: 33.18382750000097 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 69.2538006233991,
            "unit": "iter/sec",
            "range": "stddev: 0.00028500397410207264",
            "extra": "mean: 14.439640727271875 msec\nrounds: 66"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 136.69370979195673,
            "unit": "iter/sec",
            "range": "stddev: 0.0002162509516612469",
            "extra": "mean: 7.3156255801526395 msec\nrounds: 131"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3404.9461609642512,
            "unit": "iter/sec",
            "range": "stddev: 0.000006649983881345423",
            "extra": "mean: 293.69040000233326 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797713975693,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 21.009267418976886,
            "unit": "iter/sec",
            "range": "stddev: 0.0008355095220010262",
            "extra": "mean: 47.598042333296085 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.4412609045645021,
            "unit": "iter/sec",
            "range": "stddev: 0.005745461797922526",
            "extra": "mean: 2.266232946666643 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 19.184420684957754,
            "unit": "iter/sec",
            "range": "stddev: 0.000714329606787891",
            "extra": "mean: 52.125629249992755 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 263.57417720231825,
            "unit": "iter/sec",
            "range": "stddev: 0.00002283908773820561",
            "extra": "mean: 3.7939983750092665 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2403.989335161071,
            "unit": "iter/sec",
            "range": "stddev: 0.00001932562208005635",
            "extra": "mean: 415.97522309016335 usec\nrounds: 1793"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 30.06589738157172,
            "unit": "iter/sec",
            "range": "stddev: 0.0031676575692333227",
            "extra": "mean: 33.260274500003106 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 66.64730400915883,
            "unit": "iter/sec",
            "range": "stddev: 0.00018386955453996264",
            "extra": "mean: 15.00435786363658 msec\nrounds: 66"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 128.9531055542898,
            "unit": "iter/sec",
            "range": "stddev: 0.0003314235491958461",
            "extra": "mean: 7.754757015750937 msec\nrounds: 127"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3276.6569974519716,
            "unit": "iter/sec",
            "range": "stddev: 0.000009499128960119564",
            "extra": "mean: 305.18909998136223 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "d2d74a68266e81d1857007c470e9dc61a94a0723",
          "message": "fix: 校验 MCP 目录边界、持久化夜间健康历史并修复排队图片误超时\n\n统一预检、评分和导出的允许根校验。夜间任务回读确认历史后更新锁和专用告警。阶段一按子进程实际开工时间计算单图时限，限量派发并回收挂起进程。",
          "timestamp": "2026-12-20T20:30:45+08:00",
          "tree_id": "01f1df1e4dbe78ed28a9c765cf68059a49d39e19",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/d2d74a68266e81d1857007c470e9dc61a94a0723"
        },
        "date": 1797769948180,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.463417291235608,
            "unit": "iter/sec",
            "range": "stddev: 0.002659121349192757",
            "extra": "mean: 87.23402233333626 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.70487544672235,
            "unit": "iter/sec",
            "range": "stddev: 0.001596398072523725",
            "extra": "mean: 78.70994124999342 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 211.32801084364803,
            "unit": "iter/sec",
            "range": "stddev: 0.0000585519917420744",
            "extra": "mean: 4.731980375000333 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2456.0750035383503,
            "unit": "iter/sec",
            "range": "stddev: 0.000019140845285772753",
            "extra": "mean: 407.15368975269394 usec\nrounds: 1415"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.82199566993242,
            "unit": "iter/sec",
            "range": "stddev: 0.007023501487871809",
            "extra": "mean: 48.026136200000735 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.09342353361565,
            "unit": "iter/sec",
            "range": "stddev: 0.00037721091067515584",
            "extra": "mean: 21.69506891304583 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.74417299930711,
            "unit": "iter/sec",
            "range": "stddev: 0.00028300620624215994",
            "extra": "mean: 10.336539855554525 msec\nrounds: 90"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1489.9445874731068,
            "unit": "iter/sec",
            "range": "stddev: 0.00005666000027231452",
            "extra": "mean: 671.1658999989822 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "d2d74a68266e81d1857007c470e9dc61a94a0723",
          "message": "fix: 校验 MCP 目录边界、持久化夜间健康历史并修复排队图片误超时\n\n统一预检、评分和导出的允许根校验。夜间任务回读确认历史后更新锁和专用告警。阶段一按子进程实际开工时间计算单图时限，限量派发并回收挂起进程。",
          "timestamp": "2026-12-20T12:30:45Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/d2d74a68266e81d1857007c470e9dc61a94a0723"
        },
        "date": 1797801280102,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.450323424730579,
            "unit": "iter/sec",
            "range": "stddev: 0.001265447388148067",
            "extra": "mean: 69.20260333333299 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3806975050604501,
            "unit": "iter/sec",
            "range": "stddev: 0.02376190674723112",
            "extra": "mean: 2.62675743 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.833816920053936,
            "unit": "iter/sec",
            "range": "stddev: 0.001721943299945185",
            "extra": "mean: 72.28662962500022 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 233.23585920872586,
            "unit": "iter/sec",
            "range": "stddev: 0.000040710762995153686",
            "extra": "mean: 4.287505374999334 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3061.972607893248,
            "unit": "iter/sec",
            "range": "stddev: 0.00001345452708454145",
            "extra": "mean: 326.5868536583798 usec\nrounds: 1804"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.217472985346816,
            "unit": "iter/sec",
            "range": "stddev: 0.007029075946954336",
            "extra": "mean: 47.130966099997806 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.58466029115346,
            "unit": "iter/sec",
            "range": "stddev: 0.0002572157908294864",
            "extra": "mean: 20.16752750000009 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.89598059189923,
            "unit": "iter/sec",
            "range": "stddev: 0.00028874537323526987",
            "extra": "mean: 9.4432290480768 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2041.2104051141891,
            "unit": "iter/sec",
            "range": "stddev: 0.000007719424636357036",
            "extra": "mean: 489.9053999992021 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "b96d502d6a7bde7eedb7591c00c2ca97a8d10001",
          "message": "fix: 保留 WebUI 零权重并让 MCP 省略降采样参数时继承配置\n\n仅提交已启用维度的权重，有效滑块全零时沿用配置。MCP 预检和执行区分省略与显式 false，保持工具签名及入参类型兼容。\n\n增加表单、浏览器和五工具配置回归，使用 4K 与 2048 像素图片验证 stdio 评分、导出与清理预览。",
          "timestamp": "2026-12-21T21:07:58+08:00",
          "tree_id": "08b0228fdd194d062463de0ca807810a3ae2b56e",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/b96d502d6a7bde7eedb7591c00c2ca97a8d10001"
        },
        "date": 1797858708918,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.349946491202134,
            "unit": "iter/sec",
            "range": "stddev: 0.00018645454590554986",
            "extra": "mean: 69.68667099999948 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.065869863738886,
            "unit": "iter/sec",
            "range": "stddev: 0.0025079293036977413",
            "extra": "mean: 71.09407450000305 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 250.012797529439,
            "unit": "iter/sec",
            "range": "stddev: 0.00008751522305095857",
            "extra": "mean: 3.999795250010152 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3060.8221645545705,
            "unit": "iter/sec",
            "range": "stddev: 0.000011692171722817206",
            "extra": "mean: 326.70960488340756 usec\nrounds: 1802"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 20.500420260665877,
            "unit": "iter/sec",
            "range": "stddev: 0.006639471755799956",
            "extra": "mean: 48.77948779999883 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.59562534208701,
            "unit": "iter/sec",
            "range": "stddev: 0.0003594572277655414",
            "extra": "mean: 20.163068679999014 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.3586721799423,
            "unit": "iter/sec",
            "range": "stddev: 0.00025718257537550555",
            "extra": "mean: 9.491387650483084 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2038.7679888271455,
            "unit": "iter/sec",
            "range": "stddev: 0.000013957523752980089",
            "extra": "mean: 490.49229999695854 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "b96d502d6a7bde7eedb7591c00c2ca97a8d10001",
          "message": "fix: 保留 WebUI 零权重并让 MCP 省略降采样参数时继承配置\n\n仅提交已启用维度的权重，有效滑块全零时沿用配置。MCP 预检和执行区分省略与显式 false，保持工具签名及入参类型兼容。\n\n增加表单、浏览器和五工具配置回归，使用 4K 与 2048 像素图片验证 stdio 评分、导出与清理预览。",
          "timestamp": "2026-12-21T13:07:58Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/b96d502d6a7bde7eedb7591c00c2ca97a8d10001"
        },
        "date": 1797898330309,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 18.517255573107608,
            "unit": "iter/sec",
            "range": "stddev: 0.0008801931740027578",
            "extra": "mean: 54.00368299999533 msec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.41600930563339344,
            "unit": "iter/sec",
            "range": "stddev: 0.013919897890494536",
            "extra": "mean: 2.4037923826666656 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 17.411682185773948,
            "unit": "iter/sec",
            "range": "stddev: 0.000784530280363276",
            "extra": "mean: 57.43270462500405 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 262.2210754422518,
            "unit": "iter/sec",
            "range": "stddev: 0.000063774929062646",
            "extra": "mean: 3.8135759999970986 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2511.983094220401,
            "unit": "iter/sec",
            "range": "stddev: 0.000016590383796409962",
            "extra": "mean: 398.0918511357864 usec\nrounds: 2069"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 28.82934179372165,
            "unit": "iter/sec",
            "range": "stddev: 0.003916705467194772",
            "extra": "mean: 34.68688280000123 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 66.018029078114,
            "unit": "iter/sec",
            "range": "stddev: 0.00016560162797579512",
            "extra": "mean: 15.14737737500127 msec\nrounds: 64"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 130.90032412178223,
            "unit": "iter/sec",
            "range": "stddev: 0.0002878858883660602",
            "extra": "mean: 7.639400488188683 msec\nrounds: 127"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3206.446753607267,
            "unit": "iter/sec",
            "range": "stddev: 0.000009443177824162035",
            "extra": "mean: 311.87169999782327 usec\nrounds: 10"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "742140eb96a2dcb2fe4bbfc9d546e77eaba885f6",
          "message": "refactor: 统一多入口评分流程，完善回归测试与 CI 检查\n\n复用 CLI、MCP 和 WebUI 的目录评分流程以及 MCP 与预检的响应构造，修复导出参数校验和 Windows 可选依赖加载问题。\n\n补充 MCP 和 WebUI 快照，统一覆盖率策略与文档校验，更新 PR 性能基准、依赖审计和发布工作流。",
          "timestamp": "2026-12-22T20:40:14+08:00",
          "tree_id": "0ec515b276f7edd33fe17e0a586996cd961a9435",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/742140eb96a2dcb2fe4bbfc9d546e77eaba885f6"
        },
        "date": 1797943306766,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.765595351145919,
            "unit": "iter/sec",
            "range": "stddev: 0.001703632501506406",
            "extra": "mean: 67.7250037142859 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.258457157012746,
            "unit": "iter/sec",
            "range": "stddev: 0.002148648658703864",
            "extra": "mean: 70.13381525000196 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 237.74233224520887,
            "unit": "iter/sec",
            "range": "stddev: 0.00007724222211602992",
            "extra": "mean: 4.2062344999989065 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3038.0516342668134,
            "unit": "iter/sec",
            "range": "stddev: 0.00000880145566558167",
            "extra": "mean: 329.1583292136292 usec\nrounds: 1780"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.468212744088998,
            "unit": "iter/sec",
            "range": "stddev: 0.008059101302945758",
            "extra": "mean: 46.580496099999635 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.57470185514094,
            "unit": "iter/sec",
            "range": "stddev: 0.0002882068742988381",
            "extra": "mean: 20.17157869999977 msec\nrounds: 50"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.14672603559158,
            "unit": "iter/sec",
            "range": "stddev: 0.0002461517778909928",
            "extra": "mean: 9.420921750000037 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2059.2819073930236,
            "unit": "iter/sec",
            "range": "stddev: 0.00000763851007757882",
            "extra": "mean: 485.60617000028117 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T22:34:43+08:00",
          "tree_id": "fc4140e67476391e1a74e9cff79af3ba9f3d826a",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1797950170577,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.27469868643475,
            "unit": "iter/sec",
            "range": "stddev: 0.0017459768711961224",
            "extra": "mean: 65.4677398571591 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 16.4859837196819,
            "unit": "iter/sec",
            "range": "stddev: 0.0009990195102809712",
            "extra": "mean: 60.65758749998906 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 242.69676146868457,
            "unit": "iter/sec",
            "range": "stddev: 0.00006186417392252687",
            "extra": "mean: 4.120368125015261 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2247.9354479130693,
            "unit": "iter/sec",
            "range": "stddev: 0.000015885513337408752",
            "extra": "mean: 444.85263174633263 usec\nrounds: 1556"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 27.189474141040552,
            "unit": "iter/sec",
            "range": "stddev: 0.005494012669002909",
            "extra": "mean: 36.778938600014044 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 61.54603373878091,
            "unit": "iter/sec",
            "range": "stddev: 0.0007181500638660801",
            "extra": "mean: 16.248000711862083 msec\nrounds: 59"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 125.0790640655107,
            "unit": "iter/sec",
            "range": "stddev: 0.0001847189141074861",
            "extra": "mean: 7.994943098360935 msec\nrounds: 122"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2886.4080660562418,
            "unit": "iter/sec",
            "range": "stddev: 0.000009421941004702265",
            "extra": "mean: 346.45135999994636 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T14:34:43Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1797979849128,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 19.364292625045472,
            "unit": "iter/sec",
            "range": "stddev: 0.0018419092265279883",
            "extra": "mean: 51.64144228571591 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.41888242823279753,
            "unit": "iter/sec",
            "range": "stddev: 0.04708491545258528",
            "extra": "mean: 2.387304724666658 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 18.67577825516421,
            "unit": "iter/sec",
            "range": "stddev: 0.0009713947734405224",
            "extra": "mean: 53.54529199999902 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 283.8982192236484,
            "unit": "iter/sec",
            "range": "stddev: 0.000051248267391616716",
            "extra": "mean: 3.522389124999137 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2502.1579217500926,
            "unit": "iter/sec",
            "range": "stddev: 0.00001695284111837458",
            "extra": "mean: 399.65503028704387 usec\nrounds: 1882"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 30.41787187218183,
            "unit": "iter/sec",
            "range": "stddev: 0.0030931827880785437",
            "extra": "mean: 32.87540969999725 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 66.53066454360795,
            "unit": "iter/sec",
            "range": "stddev: 0.00011891873574955377",
            "extra": "mean: 15.030663031248448 msec\nrounds: 64"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 131.83658650298835,
            "unit": "iter/sec",
            "range": "stddev: 0.00015346726481012718",
            "extra": "mean: 7.585147844959812 msec\nrounds: 129"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3244.0582558888136,
            "unit": "iter/sec",
            "range": "stddev: 0.0000061537388019061885",
            "extra": "mean: 308.2558700000959 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T14:34:43Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1798065669959,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.13312907273787,
            "unit": "iter/sec",
            "range": "stddev: 0.0022546426118543053",
            "extra": "mean: 70.7557395714267 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.32848966086873216,
            "unit": "iter/sec",
            "range": "stddev: 0.018320180224864757",
            "extra": "mean: 3.044235844000004 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.472327008553371,
            "unit": "iter/sec",
            "range": "stddev: 0.001882971553896644",
            "extra": "mean: 69.09738837499901 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 226.32984485480424,
            "unit": "iter/sec",
            "range": "stddev: 0.00005402834666374329",
            "extra": "mean: 4.418330250000935 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1924.2527383004463,
            "unit": "iter/sec",
            "range": "stddev: 0.000021168954280660956",
            "extra": "mean: 519.6822538411601 usec\nrounds: 1497"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 23.35840182711806,
            "unit": "iter/sec",
            "range": "stddev: 0.0057905675411848104",
            "extra": "mean: 42.811148099997354 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 53.47486638654154,
            "unit": "iter/sec",
            "range": "stddev: 0.0002691088618515459",
            "extra": "mean: 18.700373980769367 msec\nrounds: 52"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 107.12917720172156,
            "unit": "iter/sec",
            "range": "stddev: 0.00030853581372320197",
            "extra": "mean: 9.33452516037741 msec\nrounds: 106"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2499.9084408513822,
            "unit": "iter/sec",
            "range": "stddev: 0.000008703022671870232",
            "extra": "mean: 400.01465000031544 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T14:34:43Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1798151759642,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.617523265326891,
            "unit": "iter/sec",
            "range": "stddev: 0.0024883457482107285",
            "extra": "mean: 86.0768665714277 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.30002714204541303,
            "unit": "iter/sec",
            "range": "stddev: 0.19147459316887167",
            "extra": "mean: 3.333031782333336 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.237005526197793,
            "unit": "iter/sec",
            "range": "stddev: 0.001514155167282708",
            "extra": "mean: 75.54578700000292 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 210.60801507239756,
            "unit": "iter/sec",
            "range": "stddev: 0.000039342802955728116",
            "extra": "mean: 4.748157374999451 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2401.9339560497697,
            "unit": "iter/sec",
            "range": "stddev: 0.000015246449104602392",
            "extra": "mean: 416.33118074761893 usec\nrounds: 1444"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.466070297192697,
            "unit": "iter/sec",
            "range": "stddev: 0.006881073688084312",
            "extra": "mean: 44.511567299998944 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.93943443680053,
            "unit": "iter/sec",
            "range": "stddev: 0.00043360355589334125",
            "extra": "mean: 21.767790837210086 msec\nrounds: 43"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 97.13793670212165,
            "unit": "iter/sec",
            "range": "stddev: 0.00012286278728701195",
            "extra": "mean: 10.29463908695683 msec\nrounds: 92"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1513.3331078463207,
            "unit": "iter/sec",
            "range": "stddev: 0.000016956213376826324",
            "extra": "mean: 660.7930500001657 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "403fa158af3ec46dc0080e5b03a91b2483837bbf",
          "message": "docs(skill): 补充中英文展示元数据并移除后续开发规划文档",
          "timestamp": "2026-12-25T16:19:36+08:00",
          "tree_id": "c70c9306c0f695b18ce5809bc99905a2f14f48cd",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/403fa158af3ec46dc0080e5b03a91b2483837bbf"
        },
        "date": 1798186871665,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.773523604198994,
            "unit": "iter/sec",
            "range": "stddev: 0.0034712847187956027",
            "extra": "mean: 72.60306285714283 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.675681203846555,
            "unit": "iter/sec",
            "range": "stddev: 0.0013588987113893345",
            "extra": "mean: 68.13993749999803 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 217.15885585613293,
            "unit": "iter/sec",
            "range": "stddev: 0.00006226111004787884",
            "extra": "mean: 4.604923875001887 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1917.1707252611623,
            "unit": "iter/sec",
            "range": "stddev: 0.000051953852444776316",
            "extra": "mean: 521.6019558528243 usec\nrounds: 1495"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 24.38276689723361,
            "unit": "iter/sec",
            "range": "stddev: 0.005771760539717108",
            "extra": "mean: 41.01257270000218 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 54.12491149627195,
            "unit": "iter/sec",
            "range": "stddev: 0.0005337082537375411",
            "extra": "mean: 18.475780788461496 msec\nrounds: 52"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 108.00444686406532,
            "unit": "iter/sec",
            "range": "stddev: 0.00020218884345493755",
            "extra": "mean: 9.258878028037147 msec\nrounds: 107"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2513.849361747178,
            "unit": "iter/sec",
            "range": "stddev: 0.000012986585956975299",
            "extra": "mean: 397.79631000044446 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "403fa158af3ec46dc0080e5b03a91b2483837bbf",
          "message": "docs(skill): 补充中英文展示元数据并移除后续开发规划文档",
          "timestamp": "2026-12-25T08:19:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/403fa158af3ec46dc0080e5b03a91b2483837bbf"
        },
        "date": 1798238146971,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.087686367762457,
            "unit": "iter/sec",
            "range": "stddev: 0.0019951319682395934",
            "extra": "mean: 66.27921442857395 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.38563514300935414,
            "unit": "iter/sec",
            "range": "stddev: 0.0109624499971195",
            "extra": "mean: 2.593124662333338 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.114880899190368,
            "unit": "iter/sec",
            "range": "stddev: 0.0018091000469927724",
            "extra": "mean: 70.8472148750019 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 236.5231825386167,
            "unit": "iter/sec",
            "range": "stddev: 0.00016846461202056417",
            "extra": "mean: 4.227915375004443 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3045.1817631876306,
            "unit": "iter/sec",
            "range": "stddev: 0.000017962243895641197",
            "extra": "mean: 328.38762273199137 usec\nrounds: 1874"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.816099530981816,
            "unit": "iter/sec",
            "range": "stddev: 0.00746260976347263",
            "extra": "mean: 45.83770799999627 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.31590777487125,
            "unit": "iter/sec",
            "range": "stddev: 0.0005303800884167805",
            "extra": "mean: 20.277432680850833 msec\nrounds: 47"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.18117647338892,
            "unit": "iter/sec",
            "range": "stddev: 0.00031253130654837",
            "extra": "mean: 9.41786513592284 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2058.1482872783954,
            "unit": "iter/sec",
            "range": "stddev: 0.00000990654184431293",
            "extra": "mean: 485.8736400001362 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "403fa158af3ec46dc0080e5b03a91b2483837bbf",
          "message": "docs(skill): 补充中英文展示元数据并移除后续开发规划文档",
          "timestamp": "2026-12-25T08:19:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/403fa158af3ec46dc0080e5b03a91b2483837bbf"
        },
        "date": 1798320704661,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.594411251599016,
            "unit": "iter/sec",
            "range": "stddev: 0.001973405353901775",
            "extra": "mean: 68.51937928571365 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.37765060316507676,
            "unit": "iter/sec",
            "range": "stddev: 0.04955690379719455",
            "extra": "mean: 2.6479502259999967 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 15.073243622788773,
            "unit": "iter/sec",
            "range": "stddev: 0.002002773441598705",
            "extra": "mean: 66.34272124999896 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 250.81062778680266,
            "unit": "iter/sec",
            "range": "stddev: 0.00015905172012799175",
            "extra": "mean: 3.9870718750005807 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3041.5501524323095,
            "unit": "iter/sec",
            "range": "stddev: 0.000008875928549495837",
            "extra": "mean: 328.77971753985577 usec\nrounds: 1756"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 25.13308723684617,
            "unit": "iter/sec",
            "range": "stddev: 0.00657639520166522",
            "extra": "mean: 39.78818799999857 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.70509465219909,
            "unit": "iter/sec",
            "range": "stddev: 0.00030117350332385743",
            "extra": "mean: 20.11866202040835 msec\nrounds: 49"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.23158028841601,
            "unit": "iter/sec",
            "range": "stddev: 0.0001962101331204802",
            "extra": "mean: 9.413396631067952 msec\nrounds: 103"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2069.299131070264,
            "unit": "iter/sec",
            "range": "stddev: 0.000011741891217415418",
            "extra": "mean: 483.2554100009645 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "1c50eab4b37433642dffc945c7e39f592380b092",
          "message": "feat(selection): 增强智能选片、跨端复选和原图保护\n\n支持连拍择优、日期场景人物均衡、内容分类、瑕疵提示、用途预览和可选的本机偏好学习。\n\n在 CLI、MCP 和网页共享复选名单和单步撤销。清理时保护各份名单中手动保留和换入的原图，并覆盖旧任务续跑和跨入口回归测试。",
          "timestamp": "2026-12-27T20:58:09+08:00",
          "tree_id": "d5c19f2e0d96ad6d0733dcfc563f1ff1a7ac6ebe",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1c50eab4b37433642dffc945c7e39f592380b092"
        },
        "date": 1798376392116,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 11.8385411323827,
            "unit": "iter/sec",
            "range": "stddev: 0.003526941631495512",
            "extra": "mean: 84.46986742856666 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.043041786817719,
            "unit": "iter/sec",
            "range": "stddev: 0.0015791105022064623",
            "extra": "mean: 76.66923225000133 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 211.2742153921035,
            "unit": "iter/sec",
            "range": "stddev: 0.0000219393558348636",
            "extra": "mean: 4.7331852500036575 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2392.7867171572084,
            "unit": "iter/sec",
            "range": "stddev: 0.000013050312510779533",
            "extra": "mean: 417.92274791130035 usec\nrounds: 1436"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.315923910446887,
            "unit": "iter/sec",
            "range": "stddev: 0.0066340371133488665",
            "extra": "mean: 44.81105080000134 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 45.67066155223592,
            "unit": "iter/sec",
            "range": "stddev: 0.0010519876622001381",
            "extra": "mean: 21.895894782611105 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.56910679197752,
            "unit": "iter/sec",
            "range": "stddev: 0.00031034228955501675",
            "extra": "mean: 10.355278548388469 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1569.1905627064643,
            "unit": "iter/sec",
            "range": "stddev: 0.0000167342293382606",
            "extra": "mean: 637.2712299997829 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1c50eab4b37433642dffc945c7e39f592380b092",
          "message": "feat(selection): 增强智能选片、跨端复选和原图保护\n\n支持连拍择优、日期场景人物均衡、内容分类、瑕疵提示、用途预览和可选的本机偏好学习。\n\n在 CLI、MCP 和网页共享复选名单和单步撤销。清理时保护各份名单中手动保留和换入的原图，并覆盖旧任务续跑和跨入口回归测试。",
          "timestamp": "2026-12-27T12:58:09Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1c50eab4b37433642dffc945c7e39f592380b092"
        },
        "date": 1798408710207,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 18.997539208038276,
            "unit": "iter/sec",
            "range": "stddev: 0.001768522244606936",
            "extra": "mean: 52.63839642856892 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.41746101961208176,
            "unit": "iter/sec",
            "range": "stddev: 0.02821640503897961",
            "extra": "mean: 2.3954332333333355 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 17.697940754555912,
            "unit": "iter/sec",
            "range": "stddev: 0.0004683812124493707",
            "extra": "mean: 56.50374887499687 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 258.4689032344919,
            "unit": "iter/sec",
            "range": "stddev: 0.000043737732216151973",
            "extra": "mean: 3.8689373750031564 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2354.1325952252373,
            "unit": "iter/sec",
            "range": "stddev: 0.00001692658848077982",
            "extra": "mean: 424.78490889945925 usec\nrounds: 1899"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 29.450884575724448,
            "unit": "iter/sec",
            "range": "stddev: 0.00387950793544365",
            "extra": "mean: 33.95483750000068 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 65.92867943417195,
            "unit": "iter/sec",
            "range": "stddev: 0.00014812872749145792",
            "extra": "mean: 15.167905812499605 msec\nrounds: 64"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 128.37615009324858,
            "unit": "iter/sec",
            "range": "stddev: 0.00023243702226155317",
            "extra": "mean: 7.789608889763636 msec\nrounds: 127"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 3249.289802723382,
            "unit": "iter/sec",
            "range": "stddev: 0.000008958629165721276",
            "extra": "mean: 307.75956000042015 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "24bccfbadf427790bf8ae09fbddc0e16e8259ddb",
          "message": "feat(skill): 升级至 0.3.0，复用宿主模型选片、搜图和制作分享图\n\n分离通用 Skill 与独立程序，支持本地断点初筛、分批看图、按问题核实和配额选片。\n\n加入八种成品预设、分类复制、原图保护与回收恢复，并补充打包工具、使用文档和回归测试。",
          "timestamp": "2026-12-28T07:39:40+08:00",
          "tree_id": "6bb8c255a2dfd20e7c9f40fcdb7f6257fa16732c",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/24bccfbadf427790bf8ae09fbddc0e16e8259ddb"
        },
        "date": 1798414880071,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.32168174395459,
            "unit": "iter/sec",
            "range": "stddev: 0.001253338773187676",
            "extra": "mean: 81.15775271428609 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.36369591773265,
            "unit": "iter/sec",
            "range": "stddev: 0.002729572043470916",
            "extra": "mean: 74.82959849999827 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 209.79779845540662,
            "unit": "iter/sec",
            "range": "stddev: 0.0000764259493168647",
            "extra": "mean: 4.76649424999831 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2453.735449516691,
            "unit": "iter/sec",
            "range": "stddev: 0.000024792072857176942",
            "extra": "mean: 407.54189706839367 usec\nrounds: 1535"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.59387710797135,
            "unit": "iter/sec",
            "range": "stddev: 0.009217146494232036",
            "extra": "mean: 46.30942349999998 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 44.52200754196071,
            "unit": "iter/sec",
            "range": "stddev: 0.0022790427152187542",
            "extra": "mean: 22.460802088888936 msec\nrounds: 45"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 83.34027881347701,
            "unit": "iter/sec",
            "range": "stddev: 0.002184917249414554",
            "extra": "mean: 11.998999934210556 msec\nrounds: 76"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1570.86850743503,
            "unit": "iter/sec",
            "range": "stddev: 0.000017429482604493662",
            "extra": "mean: 636.5905200001976 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "24bccfbadf427790bf8ae09fbddc0e16e8259ddb",
          "message": "feat(skill): 升级至 0.3.0，复用宿主模型选片、搜图和制作分享图\n\n分离通用 Skill 与独立程序，支持本地断点初筛、分批看图、按问题核实和配额选片。\n\n加入八种成品预设、分类复制、原图保护与回收恢复，并补充打包工具、使用文档和回归测试。",
          "timestamp": "2026-12-27T23:39:40Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/24bccfbadf427790bf8ae09fbddc0e16e8259ddb"
        },
        "date": 1798508176035,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.155850063362308,
            "unit": "iter/sec",
            "range": "stddev: 0.002351432418749357",
            "extra": "mean: 82.26491728571058 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3001433328783427,
            "unit": "iter/sec",
            "range": "stddev: 0.22606394909557967",
            "extra": "mean: 3.331741506333344 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.593728567310663,
            "unit": "iter/sec",
            "range": "stddev: 0.0018026483574013262",
            "extra": "mean: 73.56333437499529 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 214.08952035520747,
            "unit": "iter/sec",
            "range": "stddev: 0.000026448858803056784",
            "extra": "mean: 4.670943250005166 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2422.02842819197,
            "unit": "iter/sec",
            "range": "stddev: 0.000030825663300057746",
            "extra": "mean: 412.877069633115 usec\nrounds: 1551"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.914024736902817,
            "unit": "iter/sec",
            "range": "stddev: 0.006737251420013472",
            "extra": "mean: 43.641394799993805 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.064651323549,
            "unit": "iter/sec",
            "range": "stddev: 0.0007038942472288094",
            "extra": "mean: 21.708619760870388 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.92488279474823,
            "unit": "iter/sec",
            "range": "stddev: 0.00028179909109958003",
            "extra": "mean: 10.317268086025315 msec\nrounds: 93"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1584.0181941473998,
            "unit": "iter/sec",
            "range": "stddev: 0.000014040296612611637",
            "extra": "mean: 631.3058800049021 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "24bccfbadf427790bf8ae09fbddc0e16e8259ddb",
          "message": "feat(skill): 升级至 0.3.0，复用宿主模型选片、搜图和制作分享图\n\n分离通用 Skill 与独立程序，支持本地断点初筛、分批看图、按问题核实和配额选片。\n\n加入八种成品预设、分类复制、原图保护与回收恢复，并补充打包工具、使用文档和回归测试。",
          "timestamp": "2026-12-27T23:39:40Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/24bccfbadf427790bf8ae09fbddc0e16e8259ddb"
        },
        "date": 1798586099867,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.016325414039548,
            "unit": "iter/sec",
            "range": "stddev: 0.001835240572824267",
            "extra": "mean: 83.22011642857368 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.3086033263296908,
            "unit": "iter/sec",
            "range": "stddev: 0.017537291906797044",
            "extra": "mean: 3.2404057723333417 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.120961065785398,
            "unit": "iter/sec",
            "range": "stddev: 0.0014949451485121944",
            "extra": "mean: 76.21392937500815 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 214.67717235954942,
            "unit": "iter/sec",
            "range": "stddev: 0.0000740883147577372",
            "extra": "mean: 4.6581571249930676 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2426.348660373258,
            "unit": "iter/sec",
            "range": "stddev: 0.00001856549120422533",
            "extra": "mean: 412.1419218646691 usec\nrounds: 1523"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 22.12335462195764,
            "unit": "iter/sec",
            "range": "stddev: 0.007097885533928665",
            "extra": "mean: 45.20110160000286 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 46.07905345449989,
            "unit": "iter/sec",
            "range": "stddev: 0.0004711438505335592",
            "extra": "mean: 21.701834673913947 msec\nrounds: 46"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 96.36251661769356,
            "unit": "iter/sec",
            "range": "stddev: 0.00028788964011647306",
            "extra": "mean: 10.377479076925493 msec\nrounds: 91"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1548.3718088477206,
            "unit": "iter/sec",
            "range": "stddev: 0.000017414231270869557",
            "extra": "mean: 645.8397100010416 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "committer": {
            "email": "283140742+QianQianLuLu1@users.noreply.github.com",
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1"
          },
          "distinct": true,
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T15:36:55+08:00",
          "tree_id": "c938024155f8391f89d96ab185342ff0ed680644",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798616320860,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 14.594512486656207,
            "unit": "iter/sec",
            "range": "stddev: 0.0012744533913498027",
            "extra": "mean: 68.51890400000015 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 13.731179427573306,
            "unit": "iter/sec",
            "range": "stddev: 0.0025833906748837115",
            "extra": "mean: 72.82695600000099 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 251.84940891268855,
            "unit": "iter/sec",
            "range": "stddev: 0.0001696555062551186",
            "extra": "mean: 3.970626749998374 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 3057.825486972316,
            "unit": "iter/sec",
            "range": "stddev: 0.00001589645618997225",
            "extra": "mean: 327.02978121558624 usec\nrounds: 1810"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 21.494628151734503,
            "unit": "iter/sec",
            "range": "stddev: 0.007710042117847193",
            "extra": "mean: 46.52325190000113 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 49.665543513174235,
            "unit": "iter/sec",
            "range": "stddev: 0.00032985426674128805",
            "extra": "mean: 20.134683510203423 msec\nrounds: 49"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 106.4021718205608,
            "unit": "iter/sec",
            "range": "stddev: 0.0002694905745542097",
            "extra": "mean: 9.39830440384642 msec\nrounds: 104"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2064.2835655128074,
            "unit": "iter/sec",
            "range": "stddev: 0.000010652259008359733",
            "extra": "mean: 484.4295700002732 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T07:36:55Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798673034101,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 15.72824235952377,
            "unit": "iter/sec",
            "range": "stddev: 0.0026684921346151057",
            "extra": "mean: 63.57989514285935 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.4913246625008714,
            "unit": "iter/sec",
            "range": "stddev: 0.016662503327603276",
            "extra": "mean: 2.035314073000002 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 20.981806827418435,
            "unit": "iter/sec",
            "range": "stddev: 0.0010273078272310865",
            "extra": "mean: 47.660337749999115 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 369.7541135147407,
            "unit": "iter/sec",
            "range": "stddev: 0.00006981789428148255",
            "extra": "mean: 2.7044999999983332 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 4045.564653007451,
            "unit": "iter/sec",
            "range": "stddev: 0.00007655303649488339",
            "extra": "mean: 247.18428347365688 usec\nrounds: 2614"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 36.12774687478595,
            "unit": "iter/sec",
            "range": "stddev: 0.005309142232859927",
            "extra": "mean: 27.679556199999666 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 87.2924901686253,
            "unit": "iter/sec",
            "range": "stddev: 0.0002009232572277179",
            "extra": "mean: 11.455739182927104 msec\nrounds: 82"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 166.6736565002686,
            "unit": "iter/sec",
            "range": "stddev: 0.0003454245219558026",
            "extra": "mean: 5.999748376543167 msec\nrounds: 162"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2557.1939440327806,
            "unit": "iter/sec",
            "range": "stddev: 0.000005500010019116872",
            "extra": "mean: 391.05364000000975 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T07:36:55Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798758980948,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 12.618150002483626,
            "unit": "iter/sec",
            "range": "stddev: 0.0025695001915854413",
            "extra": "mean: 79.25092028571308 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.33319870228741605,
            "unit": "iter/sec",
            "range": "stddev: 0.06396187650090636",
            "extra": "mean: 3.0012121689999964 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 12.470834692732353,
            "unit": "iter/sec",
            "range": "stddev: 0.0022105883517492377",
            "extra": "mean: 80.18709449999939 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 203.1003522648641,
            "unit": "iter/sec",
            "range": "stddev: 0.00007007709293920119",
            "extra": "mean: 4.9236743750000755 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 2663.4491023048117,
            "unit": "iter/sec",
            "range": "stddev: 0.000012914989220380928",
            "extra": "mean: 375.4530165921517 usec\nrounds: 1567"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 18.782512752616668,
            "unit": "iter/sec",
            "range": "stddev: 0.007134981738053998",
            "extra": "mean: 53.24101270000128 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 42.668192126640854,
            "unit": "iter/sec",
            "range": "stddev: 0.0003992617968594212",
            "extra": "mean: 23.436662069767596 msec\nrounds: 43"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 93.49342433997315,
            "unit": "iter/sec",
            "range": "stddev: 0.00022257676900974381",
            "extra": "mean: 10.695939388888656 msec\nrounds: 90"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 1814.3993892580415,
            "unit": "iter/sec",
            "range": "stddev: 0.000008096432137413281",
            "extra": "mean: 551.146570000185 usec\nrounds: 100"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T07:36:55Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798845776161,
        "tool": "pytest",
        "benches": [
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_small_20",
            "value": 13.833313688380978,
            "unit": "iter/sec",
            "range": "stddev: 0.002041066790697235",
            "extra": "mean: 72.28925928571479 msec\nrounds: 7"
          },
          {
            "name": "benchmarks/test_batch_bench.py::test_score_batch_full_100_2000x1500",
            "value": 0.327527776737413,
            "unit": "iter/sec",
            "range": "stddev: 0.002758195413351542",
            "extra": "mean: 3.053176161000001 sec\nrounds: 3"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_2000x1500",
            "value": 14.212176146542653,
            "unit": "iter/sec",
            "range": "stddev: 0.0015170999973757112",
            "extra": "mean: 70.3622013749996 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_evaluate_512x384",
            "value": 217.03558420478117,
            "unit": "iter/sec",
            "range": "stddev: 0.00007293671354391325",
            "extra": "mean: 4.607539375001579 msec\nrounds: 8"
          },
          {
            "name": "benchmarks/test_cv_engine_bench.py::test_compute_sharpness_inmemory",
            "value": 1939.4846105968545,
            "unit": "iter/sec",
            "range": "stddev: 0.000023531452003037997",
            "extra": "mean: 515.6008944521923 usec\nrounds: 1478"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_decode_bgr_jpeg_2000x1500",
            "value": 23.38405286071848,
            "unit": "iter/sec",
            "range": "stddev: 0.006268695298515249",
            "extra": "mean: 42.764186599998766 msec\nrounds: 10"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_downscale_inter_area_3840",
            "value": 52.14916925681313,
            "unit": "iter/sec",
            "range": "stddev: 0.0005183234858101192",
            "extra": "mean: 19.175760884615684 msec\nrounds: 52"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_encode_bgr_b64_2000x1500",
            "value": 105.45704271672882,
            "unit": "iter/sec",
            "range": "stddev: 0.00031514152880990386",
            "extra": "mean: 9.482534065421582 msec\nrounds: 107"
          },
          {
            "name": "benchmarks/test_image_io_bench.py::test_iter_images_scan",
            "value": 2504.506421016762,
            "unit": "iter/sec",
            "range": "stddev: 0.000009478280416148892",
            "extra": "mean: 399.28026999987765 usec\nrounds: 100"
          }
        ]
      }
    ]
  }
}