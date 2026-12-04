import importlib.util,plistlib,tempfile,unittest,zipfile
from pathlib import Path
spec=importlib.util.spec_from_file_location('review_submission',Path(__file__).with_name('review_submission.py'))
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class SubmissionTests(unittest.TestCase):
    def review(self,extras=None,config=None):
        config=config or {'ConfigurationVersion':4,'Backend':'QEMU','System':{'Architecture':'aarch64'},'Drive':[]}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'submission.zip'
            with zipfile.ZipFile(path,'w') as z:
                z.writestr('Example.utm/config.plist',plistlib.dumps(config))
                z.writestr('Example.utm/README.md','说明与来源')
                for name,data in (extras or {}).items():z.writestr(name,data)
            return module.inspect(path)
    def test_pure_configuration_is_not_marked_installer_tested(self):
        result=self.review();self.assertEqual(result['content_check'],'passed');self.assertFalse(result['publish_automatically']);self.assertEqual(result['installer_acceptance'],'not performed')
    def test_disks_and_installers_are_rejected(self):
        for name in ['disk.qcow2','installer.iso','disk.img','ROM.bin']:
            with self.subTest(name=name),self.assertRaises(ValueError):self.review({name:b'payload'})
    def test_traversal_is_rejected(self):
        with self.assertRaises(ValueError):self.review({'../README.md':b'bad'})
    def test_host_paths_are_rejected(self):
        with self.assertRaises(ValueError):self.review(config={'ConfigurationVersion':4,'Backend':'QEMU','System':{'Architecture':'aarch64'},'Information':{'Notes':'/Users/example/secret'}})

if __name__=='__main__':unittest.main()
