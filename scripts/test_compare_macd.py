import copy,importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('compare_macd',Path(__file__).with_name('compare_macd.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.c={'ConfigurationVersion':4,'Backend':'QEMU','Information':{'Name':'Private','UUID':'source'},
                'System':{'Architecture':'aarch64','MemorySize':8192},'QEMU':{'UEFIBoot':True},
                'Input':{'UsbBusSupport':'3.0'},'Display':[{'Hardware':'virtio-gpu-gl-pci'}],
                'Drive':[{'Identifier':'source-drive','ImageType':'CD','Interface':'USB','ReadOnly':True},
                         {'Identifier':'source-target','ImageName':'private.qcow2','ImageType':'Disk','Interface':'VirtIO','ReadOnly':False}],
                'Network':[{'Hardware':'virtio-net-pci','MacAddress':'source-mac','Mode':'Shared'}]}
    def test_identity_and_file_names_do_not_affect_hardware_match(self):
        other=copy.deepcopy(self.c);other['Information']={'Name':'Archive','UUID':'new'};other['Network'][0]['MacAddress']='new';other['Drive'][1]['ImageName']='blank.qcow2';other['Drive'][1]['Identifier']='new'
        self.assertEqual(m.fingerprint(self.c,{1:100}),m.fingerprint(other,{1:100}))
    def test_memory_display_input_and_network_differences_are_not_hidden(self):
        for key,field,value in [('System','MemorySize',4096),('Input','UsbBusSupport','Disabled'),('QEMU','UEFIBoot',False)]:
            other=copy.deepcopy(self.c);other[key][field]=value
            self.assertTrue(m.changes(m.fingerprint(self.c,{1:100}),m.fingerprint(other,{1:100})))
        for key,field,value in [('Display','Hardware','virtio-ramfb'),('Network','Mode','Emulated')]:
            other=copy.deepcopy(self.c);other[key][0][field]=value
            self.assertTrue(m.changes(m.fingerprint(self.c,{1:100}),m.fingerprint(other,{1:100})))
    def test_boot_order_is_compared(self):
        other=copy.deepcopy(self.c);other['Drive'].reverse()
        self.assertNotEqual(m.fingerprint(self.c,{1:100}),m.fingerprint(other,{0:100}))
    def test_target_capacity_is_compared(self):
        self.assertNotEqual(m.fingerprint(self.c,{1:100}),m.fingerprint(self.c,{1:200}))
    def test_legacy_defaults_are_not_assumed_equal(self):
        other=copy.deepcopy(self.c);other['ConfigurationVersion']=2
        self.assertNotEqual(m.fingerprint(self.c,{1:100}),m.fingerprint(other,{1:100}))

if __name__=='__main__':unittest.main()
