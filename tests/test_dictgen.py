from warp_assessment.dictgen import iter_candidates


def test_candidate_count_password():
    # password has 8 letters:
    # p(2) a(3) s(3) s(3) w(2) o(3) r(2) d(2)
    # total = 2*3*3*3*2*3*2*2 = 1296
    assert sum(1 for _ in iter_candidates("password")) == 1296


def test_contains_known_variants():
    cands = set(iter_candidates("password"))
    assert "password" in cands
    assert "Password" in cands
    assert "P@55w0rd" in cands
