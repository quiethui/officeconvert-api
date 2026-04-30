import hashlib
import os
import tempfile
import unittest
from unittest.mock import patch

import fitz
from PIL import Image

from app import create_app
from app.lib.Pdflibs import add_watermark_to_image, resolve_watermark_path


class ConversionServiceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base_dir = self.tmp.name
        os.makedirs(os.path.join(self.base_dir, 'upload'), exist_ok=True)
        os.makedirs(os.path.join(self.base_dir, 'result'), exist_ok=True)
        self.app = create_app()
        self.app.config['DEFAULT_OUTPUT_DIR'] = '/configured-output'
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_empty_params_return_json_error(self):
        resp = self.client.post('/cover/pdf/toimg', json={})

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.content_type, 'application/json; charset=utf-8')
        self.assertEqual(resp.get_json()['status'], 0)

    def test_healthcheck(self):
        resp = self.client.get('/health')

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()['status'], 1)

    def test_create_app_reads_default_output_dir_from_environment(self):
        with patch.dict(os.environ, {'FILE_CONVERTER_DEFAULT_OUTPUT_DIR': '/env-output'}):
            app = create_app()

        self.assertEqual(app.config['DEFAULT_OUTPUT_DIR'], '/env-output')

    def test_create_app_reads_default_output_dir_from_dotenv(self):
        dotenv_path = os.path.join(self.base_dir, '.env')
        with open(dotenv_path, 'w', encoding='utf-8') as file:
            file.write('FILE_CONVERTER_DEFAULT_OUTPUT_DIR=/dotenv-output # inline comment\n')

        with patch.dict(os.environ, {}, clear=True):
            app = create_app(dotenv_path=dotenv_path)

        self.assertEqual(app.config['DEFAULT_OUTPUT_DIR'], '/dotenv-output')

    def test_system_environment_overrides_dotenv(self):
        dotenv_path = os.path.join(self.base_dir, '.env')
        with open(dotenv_path, 'w', encoding='utf-8') as file:
            file.write('FILE_CONVERTER_DEFAULT_OUTPUT_DIR=/dotenv-output\n')

        with patch.dict(os.environ, {'FILE_CONVERTER_DEFAULT_OUTPUT_DIR': '/env-output'}, clear=True):
            app = create_app(dotenv_path=dotenv_path)

        self.assertEqual(app.config['DEFAULT_OUTPUT_DIR'], '/env-output')

    def test_create_app_reads_watermark_path_from_environment(self):
        watermark_path = os.path.join(self.base_dir, 'custom-watermark.png')
        Image.new('RGB', (10, 10), (255, 0, 0)).save(watermark_path)

        with patch.dict(os.environ, {'FILE_CONVERTER_WATERMARK_PATH': watermark_path}, clear=True):
            app = create_app()

        with app.app_context():
            self.assertEqual(resolve_watermark_path(self.base_dir), watermark_path)

    def test_rejects_paths_outside_base_dir(self):
        resp = self.client.post('/cover/pdf/toimg', json={
            'dir': self.base_dir,
            'path': '/../sample.pdf',
            'out_path': '/result/images',
        })

        self.assertEqual(resp.get_json()['status'], 0)
        self.assertEqual(resp.get_json()['info'], '路径不能超出工作目录')

    def test_returns_clear_error_when_pdf_file_is_missing(self):
        resp = self.client.post('/cover/pdf/toimg', json={
            'dir': self.base_dir,
            'path': '/upload/missing.pdf',
            'out_path': '/result/images',
        })

        self.assertEqual(resp.get_json()['status'], 0)
        self.assertEqual(resp.get_json()['info'], '文件不存在')

    def test_pdf_to_images_and_images_to_pdf(self):
        self._create_sample_pdf('/upload/sample.pdf')

        resp = self.client.post('/cover/pdf/toimg', json={
            'dir': self.base_dir,
            'path': '/upload/sample.pdf',
            'out_path': '/result/images',
        })
        payload = resp.get_json()

        self.assertEqual(payload['status'], 1)
        self.assertTrue(payload['data']['images'])
        first_image = payload['data']['images'][0].lstrip('/').replace('/', os.sep)
        self.assertTrue(os.path.exists(os.path.join(self.base_dir, first_image)))

        resp = self.client.post('/cover/pdf/topdf', json={
            'dir': self.base_dir,
            'out_path': '/result/images',
            'img_to_pdf': '/result/output.pdf',
        })

        self.assertEqual(resp.get_json()['status'], 1)
        self.assertTrue(os.path.exists(os.path.join(self.base_dir, 'result', 'output.pdf')))

    def test_pdf_to_images_uses_configured_output_dir_when_missing(self):
        self._create_sample_pdf('/upload/sample.pdf')
        file_md5 = self._file_md5('/upload/sample.pdf')

        resp = self.client.post('/cover/pdf/toimg', json={
            'dir': self.base_dir,
            'path': '/upload/sample.pdf',
        })
        payload = resp.get_json()

        self.assertEqual(payload['status'], 1)
        self.assertTrue(payload['data']['images'])
        first_image = payload['data']['images'][0].lstrip('/').replace('/', os.sep)
        expected_dir = os.path.join('configured-output', file_md5)
        self.assertTrue(first_image.startswith(expected_dir + os.sep))
        self.assertTrue(os.path.exists(os.path.join(self.base_dir, first_image)))
        self.assertFalse(os.path.exists(os.path.join(
            self.base_dir,
            expected_dir,
            '_upload_sample_pdf.json',
        )))
        self.assertFalse(os.path.exists(os.path.join(
            self.base_dir,
            'result',
            '_upload_sample_pdf.json',
        )))

    def test_watermark_treats_white_background_as_transparent(self):
        base_path = os.path.join(self.base_dir, 'base.png')
        watermark_path = os.path.join(self.base_dir, 'watermark.png')
        output_path = os.path.join(self.base_dir, 'output.png')

        base = Image.new('RGB', (100, 100), (80, 80, 80))
        base.save(base_path)

        watermark = Image.new('RGB', (100, 100), (255, 255, 255))
        for x in range(40, 60):
            for y in range(40, 60):
                watermark.putpixel((x, y), (255, 0, 0))
        watermark.save(watermark_path)

        add_watermark_to_image(base_path, watermark_path, output_path)
        output = Image.open(output_path).convert('RGB')

        self.assertEqual(output.getpixel((5, 5)), (80, 80, 80))
        self.assertGreater(output.getpixel((50, 50))[0], 80)

    def test_watermark_is_scaled_proportionally_and_centered(self):
        base_path = os.path.join(self.base_dir, 'base.png')
        watermark_path = os.path.join(self.base_dir, 'watermark.png')
        output_path = os.path.join(self.base_dir, 'output.png')

        Image.new('RGB', (100, 100), (80, 80, 80)).save(base_path)
        Image.new('RGB', (40, 20), (255, 0, 0)).save(watermark_path)

        add_watermark_to_image(base_path, watermark_path, output_path)
        output = Image.open(output_path).convert('RGB')

        self.assertEqual(output.getpixel((10, 10)), (80, 80, 80))
        self.assertGreater(output.getpixel((50, 50))[0], 80)

        changed = []
        for x in range(100):
            for y in range(100):
                if output.getpixel((x, y)) != (80, 80, 80):
                    changed.append((x, y))

        min_x = min(x for x, _ in changed)
        max_x = max(x for x, _ in changed)
        min_y = min(y for _, y in changed)
        max_y = max(y for _, y in changed)

        self.assertLessEqual(max_x - min_x + 1, 31)
        self.assertLessEqual(max_y - min_y + 1, 16)
        self.assertGreaterEqual(min_x, 34)
        self.assertLessEqual(max_x, 65)
        self.assertGreaterEqual(min_y, 42)
        self.assertLessEqual(max_y, 57)

    def _file_md5(self, relative_path):
        digest = hashlib.md5()
        file_path = os.path.join(self.base_dir, relative_path.lstrip('/'))
        with open(file_path, 'rb') as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b''):
                digest.update(chunk)
        return digest.hexdigest()

    def _create_sample_pdf(self, relative_path):
        pdf_path = os.path.join(self.base_dir, relative_path.lstrip('/'))
        doc = fitz.open()
        page = doc.new_page(width=200, height=120)
        page.insert_text((30, 60), 'hello convert service')
        doc.save(pdf_path)
        doc.close()


if __name__ == '__main__':
    unittest.main()
