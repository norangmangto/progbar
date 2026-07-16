import io

from progbar import Manager


class TTY(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_manager_multi_line_block_on_tty():
    buf = TTY()
    with Manager(file=buf) as mgr:
        b1 = mgr.add_bar(4, inner_width=3)
        b2 = mgr.add_spinner(width=3)
        b1.update_to(2)
        b2.tick()
    out = buf.getvalue()
    assert "\033[2A" in out
    assert "[##-]" in out


def test_manager_non_tty_sequential_lines():
    buf = io.StringIO()
    with Manager(file=buf) as mgr:
        b1 = mgr.add_bar(4, inner_width=3)
        b1.update_to(2)
        b1.update_to(4)
    out = buf.getvalue()
    assert out == "[##-]\n[###]\n"


def test_manager_write_log_interop():
    buf = TTY()
    with Manager(file=buf) as mgr:
        bar = mgr.add_bar(4, inner_width=3)
        bar.update_to(2)
        mgr.write("hello log")
    out = buf.getvalue()
    assert "hello log" in out


def test_manager_close_detaches_children():
    buf = TTY()
    mgr = Manager(file=buf)
    bar = mgr.add_bar(4, inner_width=3)
    mgr.close()
    assert bar._managed_callback is None
    assert bar._closed is True


def test_manager_has_lock():
    mgr = Manager(file=TTY())
    assert hasattr(mgr, "_lock")


def test_manager_thread_safe_concurrent_bar_updates():
    import threading

    buf = TTY()
    with Manager(file=buf) as mgr:
        bars = [mgr.add_bar(100, inner_width=3) for _ in range(5)]

        def worker(bar):
            for _ in range(50):
                bar.update(1)

        threads = [threading.Thread(target=worker, args=(b,)) for b in bars]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    assert all(b.n == 50 for b in bars)
    assert len(mgr._slots) == 5
