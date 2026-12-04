"""Query tiles (v2-dev, flaw F11): windows over the query so a photo that is only part of it can be found."""
from app.gate.retrieve import tile_boxes


def test_two_up_collage_gets_a_window_on_each_photo():
    boxes = tile_boxes((2048, 1024), (1.0, 0.5), 24)
    assert (0, 0, 1024, 1024) in boxes and (1024, 0, 2048, 1024) in boxes   # each half of the canvas
    assert len(boxes) <= 24


def test_windows_are_square_and_inside_the_image():
    for size in [(2048, 1536), (1600, 1200), (640, 480), (500, 500), (3000, 400)]:
        for x0, y0, x1, y1 in tile_boxes(size, (1.0, 0.5), 24):
            assert x1 - x0 == y1 - y0 and 0 <= x0 < x1 <= size[0] and 0 <= y0 < y1 <= size[1]


def test_grid_collage_gets_windows_near_each_cell():
    boxes = tile_boxes((2048, 1536), (1.0, 0.5), 24)
    # a 2 x 2 grid of 1024 x 768 cells: the half-height windows (768 px) cover each cell's height
    for cx, cy in [(0, 0), (1024, 0), (0, 768), (1024, 768)]:
        assert any(abs(x0 - cx) <= 384 and abs(y0 - cy) <= 384 and x1 - x0 == 768 for x0, y0, x1, y1 in boxes)


def test_the_limit_is_respected_and_the_whole_image_window_is_unique():
    boxes = tile_boxes((4000, 3000), (1.0, 0.5, 0.33), 10)
    assert len(boxes) <= 10 and len(set(boxes)) == len(boxes)
    assert tile_boxes((100, 100), (1.0,), 5) == [(0, 0, 100, 100)]
