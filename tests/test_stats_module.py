"""stats.py 覆盖率测试：用小参数跑通实验与绘图全流程。"""
import os

from app.core.stats import ensure_results, lattice_experiment, plot, reuse_experiment


def test_ensure_results(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ensure_results()
    assert os.path.isdir("results")


def test_lattice_experiment_small(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    rows = lattice_experiment(bits_list=(2, 4), m_list=(5, 8), trials=3)
    assert len(rows) == 4
    assert all(0 <= r["rate"] <= 1 for r in rows)
    assert all(r["avg_sec"] >= 0 for r in rows)
    assert os.path.isfile("results/lattice_success.csv")


def test_reuse_experiment_small(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    rows = reuse_experiment(ns=(10,), trials=3)
    assert len(rows) == 1
    assert rows[0]["rate"] == 1.0
    assert rows[0]["detect_ms"] > 0
    assert os.path.isfile("results/reuse_benchmark.csv")


def test_plot(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    rows = lattice_experiment(bits_list=(2, 4), m_list=(5, 8), trials=2)
    path = plot(rows)
    assert os.path.isfile(path)
    assert path.endswith(".png")


def test_get_z_branches():
    from app.core.curve import N
    from app.core.ecdsa import msg_hash
    from app.core.nonce_reuse import get_z
    assert get_z({"z": 123}) == 123 % N
    assert get_z({"msg_hex": b"abc".hex()}) == msg_hash(b"abc")
    assert get_z({"msg": b"abc"}) == msg_hash(b"abc")
