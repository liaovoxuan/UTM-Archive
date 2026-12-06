// Apply hardware settings and installation notes to the new VM returned by UTM. MIT license.
ObjC.import('Foundation');
function run(argv) {
  if (argv.length !== 2) throw Error('Expected new VM config and hardware profile');
  const target = argv[0], profilePath = argv[1];
  const config = $.NSMutableDictionary.alloc.initWithContentsOfFile(target);
  const profile = $.NSDictionary.dictionaryWithContentsOfFile(profilePath);
  if (!config || !profile) throw Error('Cannot read configuration');
  const system = config.objectForKey('System').mutableCopy;
  const sourceSystem = profile.objectForKey('System');
  if (ObjC.unwrap(config.objectForKey('Backend')) !== 'Apple' || ObjC.unwrap(system.objectForKey('Architecture')) !== 'aarch64') throw Error('Expected a newly created ARM64 Apple VM');
  ['CPUCount', 'MemorySize'].forEach(key => system.setObjectForKey(sourceSystem.objectForKey(key), key));
  config.setObjectForKey(system, 'System');
  ['Display', 'Virtualization', 'Serial'].forEach(key => config.setObjectForKey(profile.objectForKey(key), key));
  const networks = config.objectForKey('Network').mutableCopy;
  if (Number(networks.count) !== 1) throw Error('Expected one fresh network interface');
  const network = networks.objectAtIndex(0).mutableCopy;
  network.setObjectForKey($('Shared'), 'Mode');
  networks.replaceObjectAtIndexWithObject(0, network);
  config.setObjectForKey(networks, 'Network');
  const notes = profile.objectForKey('InstallationNotes');
  if (!notes || !ObjC.unwrap(notes).includes('English · Installation overview')) throw Error('Missing bilingual installation notes');
  const information = config.objectForKey('Information').mutableCopy;
  information.setObjectForKey(notes, 'Notes');
  config.setObjectForKey(information, 'Information');
  // Fresh UUIDs, drive IDs, filenames, MAC, hardware model, machine ID and
  // fresh EFI/auxiliary storage created by UTM are deliberately retained.
  if (!config.writeToFileAtomically(target, true)) throw Error('Could not save the new VM configuration');
  return 'Hardware profile applied to the newly created VM.';
}
