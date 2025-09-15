# #!/usr/bin/env python3
# import yaml
# import sys
# from datetime import datetime

# def extract_from_hwtopology_onts(file_path):
#     with open(file_path, 'r', encoding='utf-8') as f:
#         data = yaml.safe_load(f)

#     services, onts, unis, names = set(), set(), set(), set()
#     nni_args, servicename_values, customerid_values = set(), set(), set()

#     def find_values(obj):
#         if isinstance(obj, dict):
#             if 'hwTopology' in obj and 'onts' in obj['hwTopology']:
#                 process_onts(obj['hwTopology']['onts'])

#             for k, v in obj.items():
#                 if k == 'nni_args':
#                     if isinstance(v, list):
#                         for item in v:
#                             if isinstance(item, dict):
#                                 for kk, vv in item.items():
#                                     nni_args.add(f"{kk}:{vv}")
#                             elif isinstance(item, str):
#                                 nni_args.add(item)
#                     elif isinstance(v, str):
#                         nni_args.add(v)

#                 elif k == 'servicename':
#                     if isinstance(v, list):
#                         servicename_values.update(str(x) for x in v)
#                     else:
#                         servicename_values.add(str(v))

#                 elif k == 'customer-id':
#                     if isinstance(v, list):
#                         customerid_values.update(str(x) for x in v)
#                     else:
#                         customerid_values.add(str(v))

#                 if isinstance(v, (dict, list)):
#                     find_values(v)
#         elif isinstance(obj, list):
#             for item in obj:
#                 find_values(item)

#     def process_onts(onts_data):
#         if isinstance(onts_data, list):
#             for ont in onts_data:
#                 process_ont_item(ont)
#         elif isinstance(onts_data, dict):
#             for v in onts_data.values():
#                 process_ont_item(v)

#     def process_ont_item(ont):
#         if not isinstance(ont, dict):
#             return
#         if 'name' in ont:
#             name_val = str(ont['name'])
#             onts.add(name_val)
#             names.add(name_val)
#         if 'uniId' in ont:
#             unis.add(str(ont['uniId']))
#         for key in ['tag', 'tags', 'service', 'services']:
#             if key in ont:
#                 val = ont[key]
#                 if isinstance(val, list):
#                     services.update(str(x) for x in val)
#                 else:
#                     services.add(str(val))
#         if 'unis' in ont and isinstance(ont['unis'], list):
#             for uni in ont['unis']:
#                 if isinstance(uni, dict):
#                     if 'uniId' in uni:
#                         unis.add(str(uni['uniId']))
#                     for key in ['tag', 'tags', 'service', 'services']:
#                         if key in uni:
#                             val = uni[key]
#                             if isinstance(val, list):
#                                 services.update(str(x) for x in val)
#                             else:
#                                 services.add(str(val))

#     find_values(data)
#     return services, onts, unis, names, nni_args, servicename_values, customerid_values

# def interactive_cases(onts, unis, services, nni_args, servicename_values, customerid_values):
#     cases = []
#     onts_list = sorted(list(onts))
#     unis_list = sorted(list(unis))
#     services_list = sorted(list(services))
#     nni_args_list = sorted(list(nni_args))
#     servicename_list = sorted(list(servicename_values))
#     customerid_list = sorted(list(customerid_values))

#     print("\n🎯 Mode interactif pour générer les cases")
#     print("=" * 50)

#     while True:
#         print(f"\n📋 Case #{len(cases)+1}")
#         case_name = input("Name: ").strip()
#         if not case_name:
#             break

#         # Choisir Ont
#         print(f"\nONTs disponibles: {onts_list}")
#         ont_input = input("Ont (ont name ou index): ").strip()
#         ont_idx = 0
#         ont_ref = "*ont1"
#         if ont_input.isdigit():
#             ont_idx = int(ont_input) - 1
#             if 0 <= ont_idx < len(onts_list):
#                 ont_ref = f"*ont{ont_idx+1}"
#         else:
#             for i, ont in enumerate(onts_list):
#                 if ont == ont_input:
#                     ont_idx = i
#                     ont_ref = f"*ont{i+1}"
#                     break

#         # Uni, Service et CustomerName suivent le même index que Ont
#         uni_ref = f"*uni{ont_idx+1}" if ont_idx < len(unis_list) else "*uni1"
#         service_ref = f"*service{ont_idx+1}" if ont_idx < len(services_list) else "*service1"
#         customername_ref = f"&customerName{ont_idx+1}"

#         # Choisir PortId
#         print(f"\nNNI disponibles: {nni_args_list}")
#         portid_input = input("Sélectionne un NNI (index ou valeur): ").strip()
#         portid_val = None
#         if portid_input.isdigit():
#             idx = int(portid_input) - 1
#             if 0 <= idx < len(nni_args_list):
#                 portid_val = nni_args_list[idx]
#         else:
#             if portid_input in nni_args_list:
#                 portid_val = portid_input
#         if portid_val is None and nni_args_list:
#             print("⚠️ Valeur invalide, utilisation du premier NNI disponible.")
#             portid_val = nni_args_list[0]

#         # Choisir ServiceName
#         print(f"\nServiceName disponibles: {servicename_list}")
#         servicename_input = input("Sélectionne un ServiceName (index ou valeur): ").strip()
#         servicename_val = None
#         if servicename_input.isdigit():
#             idx = int(servicename_input) - 1
#             if 0 <= idx < len(servicename_list):
#                 servicename_val = servicename_list[idx]
#         else:
#             if servicename_input in servicename_list:
#                 servicename_val = servicename_input
#         if servicename_val is None and servicename_list:
#             servicename_val = servicename_list[0]

#         # Choisir CustomerId
#         print(f"\nCustomerId disponibles: {customerid_list}")
#         customerid_input = input("Sélectionne un CustomerId (index ou valeur): ").strip()
#         customerid_val = None
#         if customerid_input.isdigit():
#             idx = int(customerid_input) - 1
#             if 0 <= idx < len(customerid_list):
#                 customerid_val = customerid_list[idx]
#         else:
#             if customerid_input in customerid_list:
#                 customerid_val = customerid_input
#         if customerid_val is None and customerid_list:
#             customerid_val = customerid_list[0]

#         # Construire le case
#         case = {
#             'name': case_name,
#             'olts': {'portid': portid_val},
#             'ontendpoints': [{
#                 'ont': ont_ref,
#                 'uni': uni_ref,
#                 'service': service_ref,
#                 'servicename': servicename_val,
#                 'customerid': customerid_val,
#                 'customername': customername_ref,
#                 'pbitup': 1,
#                 'pbitdown': 1,
#                 'pbitexpectup': 1,
#                 'pbitexpectdown': 1,
#                 'bitrateup': 500000,
#                 'bitratedown': 500000,
#                 'circuit_id': f"F2YZ.LT5:1/1/5/10/{ont_idx}",
#                 'remote_id': customerid_val
#             }]
#         }

#         cases.append(case)
#         print(f"✅ Case ajouté: ont={ont_ref}, uni={uni_ref}, service={service_ref}, customername={customername_ref}, portid={portid_val}, servicename={servicename_val}, customerid={customerid_val}")

#         cont = input("\nAjouter un autre case? (y/N): ").lower().startswith('y')
#         if not cont:
#             break

#     return cases

# def generate_output(services, onts, unis, names, cases):
#     result = f"# hwTopology.onts variables - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\nvariables:\n"
#     result += "  services:\n"
#     for i, s in enumerate(sorted(services), 1):
#         result += f"    - &service{i} \"{s}\"\n"
#     result += "  onts:\n"
#     for i, o in enumerate(sorted(onts), 1):
#         result += f"    - &ont{i} \"{o}\"\n"
#     result += "  unis:\n"
#     for i, u in enumerate(sorted(unis), 1):
#         result += f"    - &uni{i} \"{u}\"\n"
#     result += "  names:\n"
#     for i, n in enumerate(sorted(names), 1):
#         result += f"    - &name{i} \"{n}\"\n"

#     if cases:
#         result += "\ncases:\n"
#         for case in cases:
#             result += f"  - name: {case['name']}\n"
#             result += f"    olts:\n      portid: {case['olts']['portid']}\n"
#             result += f"    ontendpoints:\n"
#             for s in case['ontendpoints']:
#                 result += f"      - ont: {s['ont']}\n"
#                 result += f"        uni: {s['uni']}\n"
#                 result += f"        service: {s['service']}\n"
#                 result += f"        servicename: {s['servicename']}\n"
#                 result += f"        customerid: {s['customerid']}\n"
#                 result += f"        customername: {s['customername']}\n"
#                 result += f"        pbitup: {s['pbitup']}\n"
#                 result += f"        pbitdown: {s['pbitdown']}\n"
#                 result += f"        pbitexpectup: {s['pbitexpectup']}\n"
#                 result += f"        pbitexpectdown: {s['pbitexpectdown']}\n"
#                 result += f"        bitrateup: {s['bitrateup']}\n"
#                 result += f"        bitratedown: {s['bitratedown']}\n"
#                 result += f"        circuit_id: {s['circuit_id']}\n"
#                 result += f"        remote_id: {s['remote_id']}\n"
#     return result

# def main():
#     if len(sys.argv) < 2:
#         print("Usage: python script.py <file.yml> [output.yml]")
#         return
#     input_file = sys.argv[1]
#     output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.replace('.yml', '_variables.yml')

#     services, onts, unis, names, nni_args, servicename_values, customerid_values = extract_from_hwtopology_onts(input_file)

#     print(f"✅ Extracted from {input_file}: {len(services)} services, {len(onts)} onts, {len(unis)} unis, {len(names)} names, {len(nni_args)} nni_args, {len(servicename_values)} servicename, {len(customerid_values)} customerid")

#     cases = interactive_cases(onts, unis, services, nni_args, servicename_values, customerid_values)
#     output = generate_output(services, onts, unis, names, cases)
#     with open(output_file, 'w', encoding='utf-8') as f:
#         f.write(output)
#     print(f"\n✅ Generated: {output_file} with {len(cases)} cases")

# if __name__ == "__main__":
#     main()
#!/usr/bin/env python3
import yaml
import sys
from datetime import datetime

def extract_from_hwtopology_onts(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    
    services, onts, unis, names = set(), set(), set(), set()
    ont_details = {}
    all_values = {'nni_args': set(), 'servicename_values': set(), 'customerid_values': set()}
    
    def search_all_values(obj):
        """Search for all possible values in the entire file"""
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, str) and 'nt-b:' in v:
                    all_values['nni_args'].add(v)
                elif k == 'servicename' and isinstance(v, str):
                    all_values['servicename_values'].add(v)
                elif k == 'customerid' and isinstance(v, str):
                    all_values['customerid_values'].add(v)
                elif isinstance(v, (dict, list)):
                    search_all_values(v)
        elif isinstance(obj, list):
            for item in obj:
                search_all_values(item)
    
    def process_ont_item(ont):
        if not isinstance(ont, dict):
            return
        
        ont_info = {
            'uniIds': [],
            'services': [],
            'tags': [],
            'nni_args': [],
            'servicename_values': [],
            'customerid_values': []
        }
        
        def extract_ont_values(obj, path=""):
            """Extract all values from this specific ONT"""
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if isinstance(v, str) and 'nt-b:' in v:
                        ont_info['nni_args'].append(v)
                    elif k == 'servicename' and isinstance(v, str):
                        ont_info['servicename_values'].append(v)
                    elif k == 'customerid' and isinstance(v, str):
                        ont_info['customerid_values'].append(v)
                    elif isinstance(v, (dict, list)):
                        extract_ont_values(v, f"{path}.{k}")
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    extract_ont_values(item, f"{path}[{i}]")
        
        # Extract values from this ONT
        extract_ont_values(ont)
        
        if 'name' in ont:
            name_val = str(ont['name'])
            onts.add(name_val)
            names.add(name_val)
            ont_info['name'] = name_val
        
        if 'uniId' in ont:
            uni_val = str(ont['uniId'])
            unis.add(uni_val)
            ont_info['uniIds'].append(uni_val)
        
        for key in ['tag', 'tags', 'service', 'services']:
            if key in ont:
                val = ont[key]
                if isinstance(val, list):
                    for item in val:
                        item_str = str(item)
                        services.add(item_str)
                        if key in ['tag', 'tags']:
                            ont_info['tags'].append(item_str)
                        else:
                            ont_info['services'].append(item_str)
                else:
                    val_str = str(val)
                    services.add(val_str)
                    if key in ['tag', 'tags']:
                        ont_info['tags'].append(val_str)
                    else:
                        ont_info['services'].append(val_str)
        
        if 'unis' in ont and isinstance(ont['unis'], list):
            for uni in ont['unis']:
                if isinstance(uni, dict):
                    # Extract values from this uni
                    extract_ont_values(uni, "uni")
                    
                    if 'uniId' in uni:
                        uni_val = str(uni['uniId'])
                        unis.add(uni_val)
                        ont_info['uniIds'].append(uni_val)
                    
                    for key in ['tag', 'tags', 'service', 'services']:
                        if key in uni:
                            val = uni[key]
                            if isinstance(val, list):
                                for item in val:
                                    item_str = str(item)
                                    services.add(item_str)
                                    if key in ['tag', 'tags']:
                                        ont_info['tags'].append(item_str)
                                    else:
                                        ont_info['services'].append(item_str)
                            else:
                                val_str = str(val)
                                services.add(val_str)
                                if key in ['tag', 'tags']:
                                    ont_info['tags'].append(val_str)
                                else:
                                    ont_info['services'].append(val_str)
        
        if ont_info.get('name'):
            ont_details[ont_info['name']] = ont_info
    
    def process_onts(onts_data):
        if isinstance(onts_data, list):
            for ont in onts_data:
                process_ont_item(ont)
        elif isinstance(onts_data, dict):
            for v in onts_data.values():
                process_ont_item(v)
    
    def find_onts(obj):
        if isinstance(obj, dict):
            if 'hwTopology' in obj and 'onts' in obj['hwTopology']:
                process_onts(obj['hwTopology']['onts'])
            for v in obj.values():
                find_onts(v)
        elif isinstance(obj, list):
            for item in obj:
                find_onts(item)
    
    # First pass: search all values
    search_all_values(data)
    # Second pass: process ONTs
    find_onts(data)
    
    return services, onts, unis, names, ont_details, all_values

def interactive_cases(onts, unis, services, ont_details, all_values):
    cases = []
    onts_list = sorted(list(onts))
    
    print("\n🎯 Générateur intelligent de cases")
    print("=" * 40)
    
    while True:
        print(f"\nCase #{len(cases)+1}")
        
        case_name = input("Name: ").strip()
        if not case_name:
            break
        
        print(f"\nONTs disponibles:")
        for i, ont_name in enumerate(onts_list, 1):
            ont_info = ont_details.get(ont_name, {})
            unis_count = len(ont_info.get('uniIds', []))
            services_count = len(ont_info.get('services', [])) + len(ont_info.get('tags', []))
            nni_count = len(ont_info.get('nni_args', []))
            servicename_count = len(ont_info.get('servicename_values', []))
            customerid_count = len(ont_info.get('customerid_values', []))
            print(f"   {i}. {ont_name} -> {unis_count} unis, {services_count} services, {nni_count} nni, {servicename_count} servicename, {customerid_count} customerid")
        
        ont_input = input("ONT (name/index): ").strip()
        
        selected_ont = None
        if ont_input.isdigit():
            idx = int(ont_input) - 1
            if 0 <= idx < len(onts_list):
                selected_ont = onts_list[idx]
        elif ont_input in onts_list:
            selected_ont = ont_input
        
        if not selected_ont:
            print("❌ ONT invalide")
            continue
        
        ont_info = ont_details.get(selected_ont, {})
        
        # Generate references
        kiwi_ref = f"*ont{onts_list.index(selected_ont)+1}"
        
        banana_ref = "*uni1"  # fallback
        if ont_info.get('uniIds'):
            first_uni = ont_info['uniIds'][0]
            unis_list = sorted(list(unis))
            if first_uni in unis_list:
                banana_ref = f"*uni{unis_list.index(first_uni)+1}"
        
        cherry_ref = "*service1"  # fallback
        ont_services = ont_info.get('services', []) + ont_info.get('tags', [])
        if ont_services:
            first_service = ont_services[0]
            services_list = sorted(list(services))
            if first_service in services_list:
                cherry_ref = f"*service{services_list.index(first_service)+1}"
        
        # Get real values from this specific ONT or fallback to global values
        portid_val = None
        if ont_info.get('nni_args'):
            portid_val = ont_info['nni_args'][0]
        elif all_values['nni_args']:
            portid_val = list(all_values['nni_args'])[0]
        else:
            portid_val = "nt-b:xfp:2"  # last resort
        
        servicename_val = None
        if ont_info.get('servicename_values'):
            servicename_val = ont_info['servicename_values'][0]
        elif all_values['servicename_values']:
            servicename_val = list(all_values['servicename_values'])[0]
        else:
            servicename_val = "DEDICATED_SERVICE"  # last resort
        
        customerid_val = None
        if ont_info.get('customerid_values'):
            customerid_val = ont_info['customerid_values'][0]
        elif all_values['customerid_values']:
            customerid_val = list(all_values['customerid_values'])[0]
        else:
            customerid_val = "CUST123456"  # last resort
        
        case = {
            'name': case_name,
            'olts': {'portid': portid_val},
            'strawberries': [{
                'kiwi': kiwi_ref,
                'banana': banana_ref,
                'cherry': cherry_ref,
                'servicename': servicename_val,
                'customerid': customerid_val,
                'watermelon': f'&customerName{len(cases)+1}',
                'peach': 1,
                'apricot': 1,
                'plum': 1,
                'pear': 1,
                'lemon': 500000,
                'lime': 500000,
                'blueberry': f'F2YZ.LT5:1/1/5/10/{len(cases)}',
                'remote_id': customerid_val
            }]
        }
        
        cases.append(case)
        print(f"✅ {selected_ont}:")
        print(f"   kiwi: {kiwi_ref}")
        print(f"   banana: {banana_ref}")
        print(f"   cherry: {cherry_ref}")
        print(f"   portid: {portid_val} {'(from ONT)' if ont_info.get('nni_args') else '(from file)'}")
        print(f"   servicename: {servicename_val} {'(from ONT)' if ont_info.get('servicename_values') else '(from file)'}")
        print(f"   customerid: {customerid_val} {'(from ONT)' if ont_info.get('customerid_values') else '(from file)'}")
        
        if not input("\nAutre case? (y/N): ").lower().startswith('y'):
            break
    
    return cases

def generate_output(services, onts, unis, names, cases):
    result = f"# Variables - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    result += "variables:\n"
    
    result += "  services:\n"
    for i, s in enumerate(sorted(services), 1):
        result += f"    - &service{i} \"{s}\"\n"
    
    result += "  onts:\n"
    for i, o in enumerate(sorted(onts), 1):
        result += f"    - &ont{i} \"{o}\"\n"
    
    result += "  unis:\n"
    for i, u in enumerate(sorted(unis), 1):
        result += f"    - &uni{i} \"{u}\"\n"
    
    result += "  names:\n"
    for i, n in enumerate(sorted(names), 1):
        result += f"    - &name{i} \"{n}\"\n"
    
    if cases:
        result += "\ncases:\n"
        for case in cases:
            result += f"  - name: {case['name']}\n"
            result += f"    olts:\n"
            result += f"      portid: {case['olts']['portid']}\n"
            result += f"    strawberries:\n"
            for s in case['strawberries']:
                result += f"      - kiwi: {s['kiwi']}\n"
                result += f"        banana: {s['banana']}\n"
                result += f"        cherry: {s['cherry']}\n"
                result += f"        servicename: {s['servicename']}\n"
                result += f"        customerid: {s['customerid']}\n"
                result += f"        watermelon: {s['watermelon']}\n"
                result += f"        peach: {s['peach']}\n"
                result += f"        apricot: {s['apricot']}\n"
                result += f"        plum: {s['plum']}\n"
                result += f"        pear: {s['pear']}\n"
                result += f"        lemon: {s['lemon']}\n"
                result += f"        lime: {s['lime']}\n"
                result += f"        blueberry: {s['blueberry']}\n"
                result += f"        remote_id: {s['remote_id']}\n"
    
    return result

def main():
    if len(sys.argv) < 2:
        print("Usage: python script.py <file.yml>")
        return
    
    input_file = sys.argv[1]
    output_file = input_file.replace('.yml', '_variables.yml')
    
    services, onts, unis, names, ont_details, all_values = extract_from_hwtopology_onts(input_file)
    
    print(f"Extracted: {len(onts)} onts, {len(unis)} unis, {len(services)} services")
    print(f"Global values: {len(all_values['nni_args'])} nni_args, {len(all_values['servicename_values'])} servicename, {len(all_values['customerid_values'])} customerid")
    
    cases = interactive_cases(onts, unis, services, ont_details, all_values)
    output = generate_output(services, onts, unis, names, cases)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(output)
    
    print(f"Generated: {output_file} with {len(cases)} cases")

if __name__ == "__main__":
    main()

