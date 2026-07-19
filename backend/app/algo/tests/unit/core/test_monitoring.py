from backend.app.algo.src.monitoring import ETFSystemMonitor


def test_monitor_records_every_metric_value():
    monitor = ETFSystemMonitor()
    monitor.track_performance("model_inference", 1.0)
    monitor.track_performance("model_inference", 2.0)
    assert [
        entry["value"] for entry in monitor.performance_metrics["model_inference"]
    ] == [1.0, 2.0]
