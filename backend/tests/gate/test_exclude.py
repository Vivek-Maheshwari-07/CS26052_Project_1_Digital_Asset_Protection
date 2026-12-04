"""Leave-one-out support in retrieval: `exclude_ids` removes named works from the search (evaluation only)."""
import numpy as np
import pytest
from PIL import Image

from app.gate import retrieve as R


def _index():
    idx = R.DualIndex()
    idx.ids = ["a", "b", "c"]
    idx.owners = [None, None, None]
    idx.clip_emb = np.eye(3, R.CLIP_DIM, dtype=np.float32)
    idx.dino_emb = np.eye(3, R.DINO_DIM, dtype=np.float32)
    idx.dino_crops = np.zeros((3, R.N_CROPS, R.DINO_DIM), np.float32)

    async def no_sync(db):
        return None
    idx.sync = no_sync
    return idx


@pytest.fixture
def query_equals_work_a(monkeypatch):
    monkeypatch.setattr(R, "dual_index", _index())

    async def fake_embed(image):
        clip = np.tile(np.eye(1, R.CLIP_DIM, dtype=np.float32), (len(R.QUERY_VIEWS), 1))   # identical to work "a"
        dino = np.tile(np.eye(1, R.DINO_DIM, dtype=np.float32), (len(R.QUERY_VIEWS), 1))
        return {"clip": clip, "dino": dino}
    monkeypatch.setattr(R, "compute_embeddings_async", fake_embed)


@pytest.mark.asyncio
async def test_without_exclusion_the_identical_work_is_the_top_candidate(query_equals_work_a):
    cands, lead = await R.retrieve(Image.new("RGB", (8, 8)), db=None)
    assert cands[0].work_id == "a" and lead > 0.99


@pytest.mark.asyncio
async def test_excluded_work_is_never_a_candidate(query_equals_work_a):
    cands, lead = await R.retrieve(Image.new("RGB", (8, 8)), db=None, exclude_ids={"a"})
    assert "a" not in {c.work_id for c in cands}
    assert lead < 0.5            # the best remaining work is unrelated to the query


@pytest.mark.asyncio
async def test_excluding_everything_returns_no_candidates(query_equals_work_a):
    cands, _ = await R.retrieve(Image.new("RGB", (8, 8)), db=None, exclude_ids={"a", "b", "c"})
    assert cands == []
