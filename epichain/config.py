"""
Configuration management for CDC addresses and disease types.
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv


class NetworkConfig:
    """Network configurations for different blockchains."""
    
    NETWORKS = {
        "ethereum_sepolia": {
            "name": "Ethereum Sepolia Testnet",
            "rpc_url": "https://sepolia.infura.io/v3/demo",
            "chain_id": 11155111,
            "currency": "ETH",
            "explorer": "https://sepolia.etherscan.io",
            "faucets": ["https://sepoliafaucet.com/", "https://sepolia-faucet.pk910.de/"],
            "cost_estimate": "High (~$1-5 per tx)",
        },
        "polygon_amoy": {
            "name": "Polygon Amoy Testnet", 
            "rpc_url": "https://rpc-amoy.polygon.technology/",
            "rpc_fallbacks": [
                "https://polygon-amoy.g.alchemy.com/v2/demo",
                "https://polygon-testnet.public.blastapi.io",
                "https://endpoints.omniatech.io/v1/matic/amoy/public"
            ],
            "chain_id": 80002,
            "currency": "POL",
            "explorer": "https://amoy.polygonscan.com",
            "faucets": ["https://faucet.polygon.technology/"],
            "cost_estimate": "Very Low (~$0.001-0.01 per tx)",
        },
        "polygon_mumbai": {
            "name": "Polygon Mumbai Testnet (DEPRECATED)", 
            "rpc_url": "https://polygon-testnet.public.blastapi.io",
            "rpc_fallbacks": [
                "https://polygon-mumbai.blockpi.network/v1/rpc/public",
                "https://endpoints.omniatech.io/v1/matic/mumbai/public",
                "https://polygontestapi.terminet.io/rpc"
            ],
            "chain_id": 80001,
            "currency": "MATIC",
            "explorer": "https://mumbai.polygonscan.com",
            "faucets": ["https://mumbaifaucet.com/"],
            "cost_estimate": "Very Low (~$0.001-0.01 per tx) - DEPRECATED",
        },
        "polygon_mainnet": {
            "name": "Polygon Mainnet",
            "rpc_url": "https://polygon-rpc.com",
            "chain_id": 137,
            "currency": "MATIC", 
            "explorer": "https://polygonscan.com",
            "faucets": [],
            "cost_estimate": "Low (~$0.01-0.1 per tx)",
        },
        "bsc_testnet": {
            "name": "Binance Smart Chain Testnet",
            "rpc_url": "https://data-seed-prebsc-1-s1.binance.org:8545",
            "chain_id": 97,
            "currency": "BNB",
            "explorer": "https://testnet.bscscan.com",
            "faucets": ["https://testnet.binance.org/faucet-smart"],
            "cost_estimate": "Very Low (~$0.001-0.01 per tx)",
        }
    }
    
    @classmethod
    def get_network(cls, network_name: str) -> Dict:
        """Get network configuration by name."""
        if network_name not in cls.NETWORKS:
            raise ValueError(f"Unknown network: {network_name}. Available: {list(cls.NETWORKS.keys())}")
        return cls.NETWORKS[network_name]
    
    @classmethod
    def list_networks(cls) -> list:
        """List all available networks."""
        return list(cls.NETWORKS.keys())


class CDCConfig:
    """Manages CDC addresses and disease reporting configuration."""
    
    # Default CDC addresses organized by category
    DEFAULT_ADDRESSES = {
        "infectious_disease": {
            "covid_positive": "0x0A51daAdb4bB621Ffc1A3EBD962E7c4C60A43b32",
            "covid_negative": "0xe1423AB0f0c22E0986708bEf9a8Af9f403d33672",
            "flu_positive": "0x651aeD774dFeC2455283e6D85f4B783bDeF58C11",
            "strep_positive": "0xEfaacec157D7D189F73FB3F283cb5f4B16C32145",
            "zombie_detected": "0x1234567890123456789012345678901234567890",
            "zombie_bite": "0x2345678901234567890123456789012345678901",
            "zombie_cure": "0x3456789012345678901234567890123456789012",
        },
        "metabolic": {
            "a1c_high": "0x7c0C6a72CC08933Cf23961e05cDF7697df0Bd172",
        },
        # US States - COVID and Zombie addresses
        "us_states": {
            "alabama_covid_positive": "0x96b1ad37790c0df3f6bbb4786d44c067be1cdadd",
            "alabama_covid_negative": "0x2f1643bd8fea29cb43191bc69352b77ff7bc08ab",
            "alabama_zombie_detected": "0x199271e28214df6f1cf429df577dc44ef33a8c69",
            "alabama_zombie_bite": "0x755e3fe050b4f496443f7b17ba019c0ed6179a95",
            "alabama_zombie_cure": "0x14acded0cc29013a76617dd765e4f835b26cd31b",
            "alaska_covid_positive": "0xd3dce448fdc388fa84603800ba404da418be61e7",
            "alaska_covid_negative": "0xad0979676b621922a7e6047662d498f2175dde79",
            "alaska_zombie_detected": "0x1c8077a911b04c39a970798e5fa1178e605f7b45",
            "alaska_zombie_bite": "0xe18d930e10b09e35a24a27a8a8e2f752a3a23101",
            "alaska_zombie_cure": "0x92997c95f4a648d04985e8e89a2e1da83098ee03",
            "arizona_covid_positive": "0xb3e268eaeef655c773987e2fd3da0cad700736c0",
            "arizona_covid_negative": "0x4f45deaadc69d92563b496595b45a2a37a9c9209",
            "arizona_zombie_detected": "0x1a44c6e8c40e02352dd6feefe6e3a65a879d09f0",
            "arizona_zombie_bite": "0x01ac07d7071938604dd7ef56cc41dcbc5cd59839",
            "arizona_zombie_cure": "0xaa7f6a56f2a98e1aaaa6a38652cff118f8b19918",
            "arkansas_covid_positive": "0x8a26b4cf1d1f051b6750fe9b1643d2151e355e77",
            "arkansas_covid_negative": "0x49fd62fc52bdb5d55fcdd05b8403799da20d7f61",
            "arkansas_zombie_detected": "0x24430ec47105b1f6536cabded81f29d90809aaa9",
            "arkansas_zombie_bite": "0xf90573d1b54e3ba578a4bdbb06d1747ca118f83f",
            "arkansas_zombie_cure": "0x396df59be78777d0728e0def771bda0bcf400940",
            "california_covid_positive": "0x5ecf57f0ba3fa289cca8c1e3ab17e34b7706c7f9",
            "california_covid_negative": "0x7faad8bbdb665c1b62391d4196e981c5c69bf636",
            "california_zombie_detected": "0x24fc5bc2555b62c66d7a355d3e46dc229e694999",
            "california_zombie_bite": "0x13f4f40eebe7c2fb86c3de2a61f1064596553468",
            "california_zombie_cure": "0xb86ec89df8b536a8e429cc45f4ec9bfd8e9cfd3f",
            "colorado_covid_positive": "0xc3d917438bdffa479f6ae2436d9b1bb23f9f5a2b",
            "colorado_covid_negative": "0x1047bf40bb8866290384fd50fe242efcd9ed8a5e",
            "colorado_zombie_detected": "0xa710eb6e80d95457ee715ce09bc43d5ba4da5113",
            "colorado_zombie_bite": "0xa06891476e222374f2bccdda7d67cce99b68940a",
            "colorado_zombie_cure": "0x44e475433cec3fa5166bb157ca3f29bb25a934c0",
            "connecticut_covid_positive": "0xa1ae6daa97dac62a24473303e0e174a93c632cae",
            "connecticut_covid_negative": "0x5f137eceb41ff4589b6bc0db8a0e40d6c901b64a",
            "connecticut_zombie_detected": "0x0ef318d6f884e0fde46000d57c8216a57ead16c4",
            "connecticut_zombie_bite": "0x67a4e4f4f9438792c8fef5ffc702447000266ca9",
            "connecticut_zombie_cure": "0xf451ff703f542ffff3b571c9f8dc854d84523425",
            "delaware_covid_positive": "0xd0aa0c58a233e15afa45ce3b93c189a1064409e2",
            "delaware_covid_negative": "0x109dc55d33ab3edbc70e5d54ccef43cc4f25dd24",
            "delaware_zombie_detected": "0x66cde3b715264d66702abe53bef37ba26206e54a",
            "delaware_zombie_bite": "0x1fa73a105296da87e9fc6e9c4b8dbaeac8708920",
            "delaware_zombie_cure": "0x8d83dcf18b5d844c00b6a12f4a28f403c274ffbf",
            "florida_covid_positive": "0x2797f44fd84ac22ec7a87e82134d6d46dd807edb",
            "florida_covid_negative": "0x2b519c6db185fe75d99cf34f8f15ff45b2b184e0",
            "florida_zombie_detected": "0xbe18952807f1f87c22b2d8bbb296368f2730a86b",
            "florida_zombie_bite": "0x62becf450ff21f5c2ba40fe565e8e81b143a3565",
            "florida_zombie_cure": "0x7ef50d46757138f360d17bf0f949cb4c88ab4b33",
            "georgia_covid_positive": "0x9e7bd3c92508625d8d7acf854ef13016eac65d55",
            "georgia_covid_negative": "0x06970e772a8dbf70cb2b0dd201cc12a1f331d427",
            "georgia_zombie_detected": "0x58353bc06ecb1d3a1f1452bb334512f8a3c7ba02",
            "georgia_zombie_bite": "0x1d24f6ef8df9af6e49bdbac2ff662e804a416926",
            "georgia_zombie_cure": "0x163fb068256b2b9d49d93dc01029ae2aa6b6b416",
            "hawaii_covid_positive": "0x438a487cc0e6b77ebed5caaec9cfa9142f6e1447",
            "hawaii_covid_negative": "0x8e7496784aff0ab73452c03f6e134aee94de9f0d",
            "hawaii_zombie_detected": "0x4475580f78fd6c7ead4c6862e22c589cb1dce1a9",
            "hawaii_zombie_bite": "0x9eb4303b274d2b5d6fcb9d86a77b7c091811f94a",
            "hawaii_zombie_cure": "0x8458d429796571810bac92d912ce2a1d93377a3c",
            "idaho_covid_positive": "0xcc86c0f0af49d4da8d6792eb022ccc78d582e93c",
            "idaho_covid_negative": "0x43a7932793247d6157ad521374bff3bcdb2d8f8c",
            "idaho_zombie_detected": "0x556b098373bc28f101b411a683e1b52601c989f2",
            "idaho_zombie_bite": "0x2485cf1eb400b451c2afb120aa5bf7f482858bc9",
            "idaho_zombie_cure": "0x9cc6d0110cb68c321ba1ab53851d35ee25c2198c",
            "illinois_covid_positive": "0x90f68c33590572b03cf9b16d02c5515a79a436b7",
            "illinois_covid_negative": "0x3861cb5c82ced88723c43e9b8d3ae5484457898a",
            "illinois_zombie_detected": "0x7840b2ff0caaf2bcb1fc48d9a6a33aa4c298ed77",
            "illinois_zombie_bite": "0x6e1efc825f8771a0f63470a298ca3916715d0216",
            "illinois_zombie_cure": "0x4e38ec47783b18b10cf89d391dcbda7a82cf19fa",
            "indiana_covid_positive": "0xb8d798717144ee51300afb37566a1db9c21ee5b5",
            "indiana_covid_negative": "0xe7fd14b6c357302c31c238fb7aad5d8ca976f90c",
            "indiana_zombie_detected": "0x3047aaa93cca1f195f5234033915f457576c3556",
            "indiana_zombie_bite": "0x4dcf0f0da7638c7054adde2a0e33ce2ab115d3ce",
            "indiana_zombie_cure": "0xe15c533149d9aae7d638dc75d0161dce491b0072",
            "iowa_covid_positive": "0xe139a636247c4a1e102bba06e1aafd38bce79d14",
            "iowa_covid_negative": "0x03b5429c633de7f2753f51b9f2436cbc9f2cbc4c",
            "iowa_zombie_detected": "0x50bf3c08f60686cbfc0401fbad8e69f5d963fd09",
            "iowa_zombie_bite": "0x58ff96934884c1a6d26753ca4675c41b2bc81b22",
            "iowa_zombie_cure": "0xb39abbc1de1f1690d8b3159821bf4a2c2395ae9f",
            "kansas_covid_positive": "0x0b38f97c7f6a0c4bea4f1b1a9291abb199db406f",
            "kansas_covid_negative": "0x473312e61059d9d3bc2dd309a3007ce9cb7ab503",
            "kansas_zombie_detected": "0x4f853d435e77103e0e8abfcf159584ed5c37e738",
            "kansas_zombie_bite": "0x391412d08c0f0de1d0bc8744ac6c1f45513580a9",
            "kansas_zombie_cure": "0x055e99084dac44c3c26d9454cccdc6ba329e9dbd",
            "kentucky_covid_positive": "0xd91809213bf5bd4a220c1f635204e39e1c8a4e62",
            "kentucky_covid_negative": "0x6c66ad6df8d919e0fa4eaa0ba292eb63fa0e79b9",
            "kentucky_zombie_detected": "0x569cc9158a43c806912a1a32340299ad34a2a068",
            "kentucky_zombie_bite": "0x93e4c365024ec74482a07438485ffb9d74a10bb5",
            "kentucky_zombie_cure": "0xcbb23d1c026a61fb28595f1420ddb2d1ba267c1a",
            "louisiana_covid_positive": "0x4228879986dffb6c6beca3e3a0ae0d4300bf8f2e",
            "louisiana_covid_negative": "0xddfd590a0cedb3271eafc2a21c46f2e3e3e4295e",
            "louisiana_zombie_detected": "0xd3b861af016fbdb85f1170fbb7f3bf243ebf123b",
            "louisiana_zombie_bite": "0x4c06468d5cef3c5e9cbc0b8dde3e97cb14a3d433",
            "louisiana_zombie_cure": "0x128010502b4e4876cabea631fe0b248c8652d4f2",
            "maine_covid_positive": "0x7530b789ee25e5326b4cb2a66519484c8d68e365",
            "maine_covid_negative": "0xbeced4a4d2ecd2f1e731433d0a4df4ae65f4faf0",
            "maine_zombie_detected": "0x9606c13e3425526c6446fa411c139fc2847e85d1",
            "maine_zombie_bite": "0x3bfff473768b53803207d28c4220bafbe2f8cfb8",
            "maine_zombie_cure": "0x698c8742b5b5037fa818958517cf195f3d19417c",
            "maryland_covid_positive": "0x5de1729e41cbff43dd703dda42274f27b8762d21",
            "maryland_covid_negative": "0xa62d9f569ec5b78d7ed2a1569e4224cf4bc58cea",
            "maryland_zombie_detected": "0xdda5eeabba02835e26d2fa7a2972ad203191630d",
            "maryland_zombie_bite": "0x064d1ba7a5f63194ab96d68a5361be2820999351",
            "maryland_zombie_cure": "0x69edfe8040dca4b073ed0a6fdb6153b119475cbb",
            "massachusetts_covid_positive": "0xbb00f0b33b65e99b221a2307ef8c0373473c7bd4",
            "massachusetts_covid_negative": "0x493be57c53ddd4a24ccc9d95807a3b6546ff5012",
            "massachusetts_zombie_detected": "0x37014204a5a4fec3d820d8dba383c7c66870cb2a",
            "massachusetts_zombie_bite": "0x6be58a0c40a63ea199482e27ffdf6acd8ec3735d",
            "massachusetts_zombie_cure": "0xfd9c7fc4fc201c10bcf0dbc69e59d3e67fa501ad",
            "michigan_covid_positive": "0x5a0582aeaec8c5929dd51ec402c5d23e37a9701c",
            "michigan_covid_negative": "0x3f8ece0ad65a99e17f3761155f028bcf5d9d67d8",
            "michigan_zombie_detected": "0xe6cc0bff24da16ddb7d71e87ea182136ec2d7793",
            "michigan_zombie_bite": "0x62b29120cb456a5d54690e151e84b8b778065299",
            "michigan_zombie_cure": "0xe0f2364882b56400c09ccf8013046773836c1846",
            "minnesota_covid_positive": "0x130d1f1e5df958779e524e8a8a68c47d210b9850",
            "minnesota_covid_negative": "0x3948cc8e1acc92a501b933b3b3c49b035aa1aeea",
            "minnesota_zombie_detected": "0xe38878a3d358778c519f3b8993663b5193426e46",
            "minnesota_zombie_bite": "0x220f9d38ed83c260a16e991eeeeb7554244f1e0b",
            "minnesota_zombie_cure": "0x79a0ca4e119de3177d997ed233ec8079040b2a73",
            "mississippi_covid_positive": "0x76a737ef20d195412ffc5b2b1d91d34a15beb546",
            "mississippi_covid_negative": "0xe7e733cc690bd0766174014b4a0591a14fa2a2fd",
            "mississippi_zombie_detected": "0xc7ef29e17fab53bf3cabf94977674c72a2885b60",
            "mississippi_zombie_bite": "0x9e1c882a48a57cf30a3c050bc5a9f920e32ecf9f",
            "mississippi_zombie_cure": "0x546f0525b8d05537fd9b385e8dd8ea3d610ddf7f",
            "missouri_covid_positive": "0xd98fe9a17540fe790655a25fefc4cf554e6629f5",
            "missouri_covid_negative": "0x6874516203e8d8027b370e199a04128b39038f02",
            "missouri_zombie_detected": "0x3de19ded866134df7d3ac47f6581ae0bd9d2b443",
            "missouri_zombie_bite": "0x7cfa1e5cde0b7f0cc37f159cf84a1d513b665e5b",
            "missouri_zombie_cure": "0x0a2e5fbca8f1523cef22745ab6a0146a22dab33d",
            "montana_covid_positive": "0x7387ae9a90977e574a3c01dcc1ea96d0a63656a1",
            "montana_covid_negative": "0x8c02d5166d33e0b5fb0e61aae2d0c45e9152bf5d",
            "montana_zombie_detected": "0x09a2e12b4bc003ab77a6e2e43c7a97ce2b73bfbb",
            "montana_zombie_bite": "0xc779691c7ac9fc0d869855aeb90d739ed30164cd",
            "montana_zombie_cure": "0x85bc5cda6ec175fea6bfe2461a15587f16f0bdac",
            "nebraska_covid_positive": "0x7c075c37a038da8ee2876f350b224dd3175b5e2e",
            "nebraska_covid_negative": "0x020f54dfbbd5fe1f61de4aca088e014d9a060a1b",
            "nebraska_zombie_detected": "0xc7590d434a4be83434c6ca769f2c782bf5fe3ae6",
            "nebraska_zombie_bite": "0xd56d4728ecc8dfe9c37131b8b5391a49ac9c4b52",
            "nebraska_zombie_cure": "0xa30e5003ce9228d074e205e49b32db6a1453e0be",
            "nevada_covid_positive": "0xf8431976e3063e2ae84ca0c47cf9835b9a5f6411",
            "nevada_covid_negative": "0x415924e387dca98ec9e720572bbfe5249fdd99ad",
            "nevada_zombie_detected": "0x953170b8f4f252a6e03c92862374f36ab385bab0",
            "nevada_zombie_bite": "0x3076e9c27b97023e9cab787c63b738e75128d70b",
            "nevada_zombie_cure": "0xb34445a11588fb3088f4708c6145b50e7b9b7f64",
            "new_hampshire_covid_positive": "0x36db01a32f3ea01cd71e549dad26ca7f9c06b4cb",
            "new_hampshire_covid_negative": "0xf95e1e0e4e85f62e9937f73b54512bdfa31c2d0c",
            "new_hampshire_zombie_detected": "0x67a18d69d58584721b00fc086a1be6332bdb6c86",
            "new_hampshire_zombie_bite": "0x7874d4b7021ff78cad55a23520ca657d54c34362",
            "new_hampshire_zombie_cure": "0x967dfce316d483aa65c8514f00a55fcaa34e5f0d",
            "new_jersey_covid_positive": "0x31281cec9e02d4cfb24d28a82db9131f6842dae6",
            "new_jersey_covid_negative": "0x42bfc4a014948e3ae4bab1320de3556d73df9f8d",
            "new_jersey_zombie_detected": "0x34119cdbb942f9f40583266690a608a8c1eff5f1",
            "new_jersey_zombie_bite": "0x4e4f30d66858b34a89a2ab80888ba4265547165e",
            "new_jersey_zombie_cure": "0xf3d54da88416ab062c8fd769e672db1de6e5b330",
            "new_mexico_covid_positive": "0x1dfb65144020edfeaeaa0a3cdb41a2b9ec391050",
            "new_mexico_covid_negative": "0xf6687523073eea7e8be7630ccab6c31cf0de8305",
            "new_mexico_zombie_detected": "0x18db4946e16df9b8c9138d0f92736543938de214",
            "new_mexico_zombie_bite": "0xe3fee0308c64869a73a345ff5b36ce4f14eb43f6",
            "new_mexico_zombie_cure": "0x166440fe4ca5eb71db3e8eea2f4cb0b24392da88",
            "new_york_covid_positive": "0x06811e3d84c98b45bb53e9b5d8c728ca89a93941",
            "new_york_covid_negative": "0xda5f65ebbed3a1dfdfbc2b40cd35a91943bf7fb0",
            "new_york_zombie_detected": "0xe7e15a4975c4ac550ef3834f889fd554024eb419",
            "new_york_zombie_bite": "0xc97d0619e6b321cd076a662c3cb2f738984bcb62",
            "new_york_zombie_cure": "0xb8d12dfc2f3e2234a9a28421aa287312c2b1bdd2",
            "north_carolina_covid_positive": "0x1076089a2f10fd194c6b1a46499e7672fce1a30a",
            "north_carolina_covid_negative": "0x0816aafcb0b681d6583e250c23be672da37293b1",
            "north_carolina_zombie_detected": "0x3738e9ef936333b861c05f5423a4d340c3dff6ff",
            "north_carolina_zombie_bite": "0x529f77eaa53392245181045ba235c86b45aef40d",
            "north_carolina_zombie_cure": "0xf5d40cd6ee7209d22b492cb024e5602a51c2048e",
            "north_dakota_covid_positive": "0x9d51623089a9eaf2bec158d813474dee71859359",
            "north_dakota_covid_negative": "0x9f3856e1d74d429b3af8d80191e532ac010cdcba",
            "north_dakota_zombie_detected": "0x7840b31bf09d1496883437078933533fa7415cbb",
            "north_dakota_zombie_bite": "0x93183a3e70cb43c87da7a7261c7c1ccb7f14377e",
            "north_dakota_zombie_cure": "0xd666eff6e19c0c46171b0ac960b01e5b4381cbbb",
            "ohio_covid_positive": "0xfac7c3b105dfdb9468d0cf4ee2c089313c9151fe",
            "ohio_covid_negative": "0xa27eb69e14f34a42a168283be5840da429d2b4a5",
            "ohio_zombie_detected": "0x4744b0529df7fef6ae2639ff398801907fe64101",
            "ohio_zombie_bite": "0x90cce1804997914a119f736c443ecf10c7f2f038",
            "ohio_zombie_cure": "0xa2382307a6c7588a9c270a72ecadf65a1c016731",
            "oklahoma_covid_positive": "0xc483a62e2affa34f2e17eb9b1fd9bb76f7e5ec33",
            "oklahoma_covid_negative": "0x6a5dfd5cc301a9953d6d978f3ec1db07473985fb",
            "oklahoma_zombie_detected": "0xe55b484d3605d749a40358a92d9dab822b577ef6",
            "oklahoma_zombie_bite": "0x92819db838c4f0b576eaaf25cb7e0bc172ac1318",
            "oklahoma_zombie_cure": "0xabbe008dce13e225cc5af492f4ae77edfe994478",
            "oregon_covid_positive": "0x6503d4ba481c27ff88130153efba6591249958a7",
            "oregon_covid_negative": "0x4a93733de23f89df9b12cd0eba45c33995265dcb",
            "oregon_zombie_detected": "0xbf155a77259617f60ab9b96e3e10bc2d0b5dc757",
            "oregon_zombie_bite": "0xc96c1cdbe8e6e9c8d5bf1fbfce4126138c6c0558",
            "oregon_zombie_cure": "0xa788925a39d0b66e0bf259f581ab944ac1489a64",
            "pennsylvania_covid_positive": "0xc0ebd8966f01b9c8c520a9e0fb78afdecb5227bc",
            "pennsylvania_covid_negative": "0xef5e897deedd9432a5d3b6a182bd57b8ced7d7d8",
            "pennsylvania_zombie_detected": "0xb80362c11916640c41ceedef253a0d1a2bed86d7",
            "pennsylvania_zombie_bite": "0x90a452d55a550d80ac52701483c552e8dd645efe",
            "pennsylvania_zombie_cure": "0x32baac16b8e84fa5c7929e72373eae1eb6637503",
            "rhode_island_covid_positive": "0x0ae68d9dfbbb71f6cd2662e2ca8f0f976343cede",
            "rhode_island_covid_negative": "0x932d063bba76984beba09f4a889a58fc3d2e30c2",
            "rhode_island_zombie_detected": "0xd35e1ebc90b498df5aff4dc8b0cd27347f7aa54b",
            "rhode_island_zombie_bite": "0x78157be2d59d5c64d3c79960a3a6ab40bde0b1e2",
            "rhode_island_zombie_cure": "0x6c5bf4fc897372c8a34498ff72ea67d662920928",
            "south_carolina_covid_positive": "0xf46c2f3ec5d57e506d0bff75f190e8b82ad49d68",
            "south_carolina_covid_negative": "0xf038efa146a4169688edcbe7efb8aa3a9b2961f9",
            "south_carolina_zombie_detected": "0x3f41b81fd68a0a28313f543c9ebc7b0df1a169ba",
            "south_carolina_zombie_bite": "0xca8a15881ee9b0aeccd8005d5760a23c88a2523b",
            "south_carolina_zombie_cure": "0x9db8a99a8182c74b9644d10705103b23ee4c5a49",
            "south_dakota_covid_positive": "0x891f6d9d34d12cc93dd035bb18f9b892abd01f4e",
            "south_dakota_covid_negative": "0x07f977d9739b6791e22a23c82bc925fc8cb268e4",
            "south_dakota_zombie_detected": "0x05d6716ac22281d7dec6c2a5020e2984fd57155a",
            "south_dakota_zombie_bite": "0x1a62025cccda11dbd2578e6fb1b761b2fd9c9c5d",
            "south_dakota_zombie_cure": "0x32bd0b38ed3520f710f1f339548e5001a41b3d82",
            "tennessee_covid_positive": "0x3cdf2dda6598b3f395dd0f29e3c39679bea3d30c",
            "tennessee_covid_negative": "0x48d5bd33dc62ccd9db057ed5f68a545bbe1d20f6",
            "tennessee_zombie_detected": "0x4674eba57bd9d8b9249487eaa7d6fca9199c3771",
            "tennessee_zombie_bite": "0x8e0b772f44b5998b6e17a99e4a5135bf9027123a",
            "tennessee_zombie_cure": "0x085c82626dfaaca218f8aaa337ebcdf57c43bab5",
            "texas_covid_positive": "0x09a16c34530b0bde65728c35bc1a8620eaa755d5",
            "texas_covid_negative": "0x11553f1ecaec4c7ae7d36b43976452f20e9347e9",
            "texas_zombie_detected": "0xe5a7bc3797cb46a008104800dafa3a4fa25d3c2c",
            "texas_zombie_bite": "0xa2ffe308984db74e2529d547caeac6eeaefc00e9",
            "texas_zombie_cure": "0x7e65951c9995d06e0828b50543dcf98ee0a5dc08",
            "utah_covid_positive": "0x0011561d441f8028eae7444c90b66dd3e21b0844",
            "utah_covid_negative": "0xa17a85361285625110853692df94639e050b4f60",
            "utah_zombie_detected": "0x8991bcc4e1d3a13c17522220991591193f031185",
            "utah_zombie_bite": "0x6e6e0a78af3b8adce04bcedc66ec05011ce51509",
            "utah_zombie_cure": "0xad291a06e6642a01e3f5517e8c59466d4858a48a",
            "vermont_covid_positive": "0x5765ea52b2d4c684977e1055c598c0fcf41c8e09",
            "vermont_covid_negative": "0xa06cf407e7689d9e787f84a51966dfe4cbf9af25",
            "vermont_zombie_detected": "0x131759bac5880dcaf31715838d252f167a3bac86",
            "vermont_zombie_bite": "0x7b31eb1fcbd5004bc3706f45cfd57de07bbfc284",
            "vermont_zombie_cure": "0x2d7fb003aca82cc72b3b91f305a21df1bd6d2ad5",
            "virginia_covid_positive": "0x694767d90493d065c8e18d83b3929d08512306b8",
            "virginia_covid_negative": "0xd2f14e17bc8d60c6e002b5246246a4083ca8885f",
            "virginia_zombie_detected": "0x0adaae4d8437041c9a9303bc750cdc66fddd6308",
            "virginia_zombie_bite": "0x9fde33e1dd30a296595996561f9db646be8cd56b",
            "virginia_zombie_cure": "0x8df4d996b08b589978be2629dc27582302d9a2e3",
            "washington_covid_positive": "0x05fe02325e494f28428ee9b6c115a013e5229fae",
            "washington_covid_negative": "0x130ad1a91cceb99350a914cb8bda6ed38011376c",
            "washington_zombie_detected": "0xb373dd754f8b36c2bbf71d339b4aea8b144da83d",
            "washington_zombie_bite": "0x565d68f5bfd4c11b6e380baaaecd0ee4b6fc7a11",
            "washington_zombie_cure": "0x36512233f871e67b6b5b8b1ad35ca31f2629661e",
            "west_virginia_covid_positive": "0x27756576d737dfa3d6b24b0d9e4219fadffde894",
            "west_virginia_covid_negative": "0xdeb3af88c84b3f4d88f3c18d264aba9211379141",
            "west_virginia_zombie_detected": "0xa61d4a9e0cd80709bb618ec566dcbc9ba8e7605d",
            "west_virginia_zombie_bite": "0x78b2728927d8101d9b598c987fd49ee3c7fba2e6",
            "west_virginia_zombie_cure": "0xcd19fb1ed0f9b81fde70ea1dd87180b8cecb0f32",
            "wisconsin_covid_positive": "0x17d9c0300245fabe38806b80c64b31a62757723c",
            "wisconsin_covid_negative": "0x7cd411c85024fceaa739ed90d940ee064f3ec1a4",
            "wisconsin_zombie_detected": "0x92b62279f7d80cd5a3e860316d4d2b06897235c7",
            "wisconsin_zombie_bite": "0xabca24d3064ab6cbd293d8835ad00b301aebe0fc",
            "wisconsin_zombie_cure": "0x8bb59682d2022071d30f12f353ef0115882aa021",
            "wyoming_covid_positive": "0x4c13a9918d03b827285fd6064030863f485ea64a",
            "wyoming_covid_negative": "0x894590655623dc22f13897e4a786ebb9a152e543",
            "wyoming_zombie_detected": "0xb22b9d01f3ed5f52ca1b723b8cd2aad783c947dc",
            "wyoming_zombie_bite": "0xbe5432901fca61ae4cda8fbe1bef89e9eb509c31",
            "wyoming_zombie_cure": "0xdb11ca0f1aa331d36e3593b9497a825779fc9012",
        }
    }
    
    def __init__(self, config_file: Optional[str] = None, network: str = "polygon_amoy"):
        """Initialize CDC configuration."""
        if config_file:
            load_dotenv(config_file)
        else:
            load_dotenv()  # Load from .env file if it exists
        
        # Load network configuration
        self.network_name = os.getenv("NETWORK", network)
        self.network_config = NetworkConfig.get_network(self.network_name)
        
        self.addresses = self._load_addresses()
        self.categories = self._organize_by_categories()
        self.rpc_url = os.getenv("RPC_URL", self.network_config["rpc_url"])
        self.chain_id = int(os.getenv("CHAIN_ID", str(self.network_config["chain_id"])))
        
    def _load_addresses(self) -> Dict[str, str]:
        """Load CDC addresses from environment or use defaults."""
        addresses = {}
        
        # Flatten the categorized addresses for backward compatibility
        for category, disease_addresses in self.DEFAULT_ADDRESSES.items():
            for disease_type, address in disease_addresses.items():
                env_key = f"CDC_{disease_type.upper()}_ADDRESS"
                addresses[disease_type] = os.getenv(env_key, address)
        
        return addresses
    
    def _organize_by_categories(self) -> Dict[str, Dict[str, str]]:
        """Organize addresses by categories."""
        categories = {}
        
        for category, disease_addresses in self.DEFAULT_ADDRESSES.items():
            if disease_addresses:  # Skip empty categories
                categories[category] = {}
                for disease_type, address in disease_addresses.items():
                    # Use the loaded address (which might be overridden by env vars)
                    categories[category][disease_type] = self.addresses.get(disease_type, address)
        
        return categories
    
    def get_address(self, disease_type: str) -> str:
        """Get CDC address for a specific disease type."""
        if disease_type not in self.addresses:
            raise ValueError(f"Unknown disease type: {disease_type}. Available: {list(self.addresses.keys())}")
        
        return self.addresses[disease_type]
    
    def add_disease_type(self, disease_type: str, address: str):
        """Add a new disease type and CDC address."""
        self.addresses[disease_type] = address
    
    def list_disease_types(self) -> list:
        """List all available disease types."""
        return list(self.addresses.keys())
    
    def update_address(self, disease_type: str, new_address: str):
        """Update CDC address for a disease type."""
        if disease_type not in self.addresses:
            raise ValueError(f"Unknown disease type: {disease_type}")
        
        self.addresses[disease_type] = new_address
    
    @property
    def currency(self) -> str:
        """Get network currency symbol."""
        return self.network_config["currency"]
    
    @property 
    def explorer_url(self) -> str:
        """Get blockchain explorer URL."""
        return self.network_config["explorer"]
    
    @property
    def cost_estimate(self) -> str:
        """Get transaction cost estimate."""
        return self.network_config["cost_estimate"]
    
    def get_network_info(self) -> Dict:
        """Get full network configuration."""
        return self.network_config.copy()
    
    def __str__(self):
        """String representation of configuration."""
        return f"CDCConfig(network={self.network_name}, chain_id={self.chain_id}, diseases={len(self.addresses)})"
