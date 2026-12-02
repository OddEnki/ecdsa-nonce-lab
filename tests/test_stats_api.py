"""API 层：/api/stats 量化实验端点测试（打桩实验函数，秒级完成）。"""
from run import create_app


def _client():
    return create_app().test_client()


def _stub_experiments(monkeypatch):
    import app.core.stats as stats_mod

    # 端点会改 RESULTS 全局变量，用 monkeypatch 保护，测试结束自动恢复
    monkeypatch.setattr(stats_mod, "RESULTS", "results")
    monkeypatch.setattr(
        stats_mod, "lattice_experiment",
        lambda bits_list, m_list, trials: [
            {"bits": 8, "m": 5, "trials": trials, "success": trials,
             "rate": 1.0, "avg_sec": 0.001}
        ],
    )
    monkeypatch.setattr(
        stats_mod, "reuse_experiment",
        lambda ns, trials: [
            {"n": 10, "trials": trials, "success": trials,
             "rate": 1.0, "detect_ms": 0.01, "recover_ms": 3.8}
        ],
    )


def test_stats_success(monkeypatch):
    """成功路径：返回结构与理论边界正确。"""
    _stub_experiments(monkeypatch)
    res = _client().post("/api/stats", json={
        "bits_list": [8], "m_list": [5], "trials": 3,
        "ns": [10], "reuse_trials": 2,
    })
    assert res.status_code == 200
    data = res.json
    assert data["lattice"][0]["bits"] == 8
    assert data["lattice"][0]["m"] == 5
    assert data["reuse"][0]["n"] == 10
    assert data["theory_bound"]["5"] == 170.7


def test_stats_empty_body_uses_defaults(monkeypatch):
    """空请求体走默认参数分支。"""
    _stub_experiments(monkeypatch)
    res = _client().post("/api/stats", json={})
    assert res.status_code == 200
    assert len(res.json["lattice"]) == 1
    assert "reuse" in res.json


def test_stats_bad_params(monkeypatch):
    """非法参数返回 400 与 error 字段。"""
    _stub_experiments(monkeypatch)
    res = _client().post("/api/stats", json={"trials": "abc"})
    assert res.status_code == 400
    assert "error" in res.json
