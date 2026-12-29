import unittest

from PIL import Image

from tastopo import image
from tastopo.dimensions import TileGrid
from tastopo.mapdata import Layer, Tile


class StitchTest(unittest.TestCase):
    def test_row_alignment_at_tile_boundary(self):
        layer = Layer('test')
        layer.properties = {'tileInfo': {
            'origin': {'x': 0, 'y': 0},
            'rows': 4,
            'lods': [{'resolution': 1}],
        }}

        # All three crops round to the same pixels. At and just beyond the
        # boundary the grid includes a third column, entirely outside the crop.
        for centre_x in (44.25, 44.5, 44.75):
            with self.subTest(centre_x=centre_x):
                grid = TileGrid(layer, 0, (centre_x, -44), (7, 6))
                tiles = []
                for col, row in grid.tiles():
                    tile = Tile(grid, layer, (col, row))
                    tile.data = image.tobytes(Image.new('RGB', (4, 4), (col, -row, 0)))
                    tiles.append(tile)

                result = image.frombytes(image.stitch(iter(tiles), grid.pixelsize(), grid.origin()))
                self.assertEqual(result.size, (7, 6))
                self.assertEqual(list(result.getdata()), [
                    (col, row, 0, 255)
                    for row in (10, 10, 10, 11, 11, 11)
                    for col in (10, 10, 10, 11, 11, 11, 11)
                ])
