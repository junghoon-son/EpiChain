"""
Geographic configuration for US states and international disease monitoring.
"""

import os
from typing import Dict, Optional
from dotenv import load_dotenv
from web3 import Web3
from .config import NetworkConfig

class GeographicConfig:
    """Manages geographic CDC addresses for US states and international locations."""
    
    # Geographic addresses organized by location
    GEOGRAPHIC_ADDRESSES = {
        # Original global addresses
        "global": {
            "covid_positive": "0x0A51daAdb4bB621Ffc1A3EBD962E7c4C60A43b32",
            "covid_negative": "0xe1423AB0f0c22E0986708bEf9a8Af9f403d33672",
            "flu_positive": "0x651aeD774dFeC2455283e6D85f4B783bDeF58C11",
            "strep_positive": "0xEfaacec157D7D189F73FB3F283cb5f4B16C32145",
            "a1c_high": "0x7c0C6a72CC08933Cf23961e05cDF7697df0Bd172",
            "zombie_detected": "0x1234567890123456789012345678901234567890",
            "zombie_bite": "0x2345678901234567890123456789012345678901",
            "zombie_cure": "0x3456789012345678901234567890123456789012",
        },
        
        # US States
        "us_states": {
            "alabama": {
                "covid_positive": "0x4Ece97620A5f2ca8DBF7a9d74C4DcdE2AF340Bf9",
                "covid_negative": "0x21621199c2e6895d59663c5A816BAf8054bb9fF5",
                "zombie_detected": "0x37260c00D6Aab389E5f0299e7254DD113beF45F4"
            },
            "alaska": {
                "covid_positive": "0x45af7d7b44990c7A403E8Dac34374b1126853b28",
                "covid_negative": "0x456b159FE254Be90Ba9ac92A2693e36451BFEe81",
                "zombie_detected": "0x79491fE8d6D33A0FD4d30d86FFF395b97B357CD3"
            },
            "arizona": {
                "covid_positive": "0xAcb62dB03AdBd2EF48e41A74980E34bDC40B9399",
                "covid_negative": "0x7ac79C7965364f40cAe540b100F924A5Db079e60",
                "zombie_detected": "0x55A150bC0Da9A4d2572A7DcC430EBcCd306900d5"
            },
            "arkansas": {
                "covid_positive": "0x879493D3D079df71594d25B908d7e93f4222Fb5c",
                "covid_negative": "0x057cd3c73a18f384013145f7d046D9965C02B1e2",
                "zombie_detected": "0x8fD3DAded9EBf281D1EBc98Fe2472b0926FD1bfC"
            },
            "california": {
                "covid_positive": "0x31D1552fCd9CDBE3692201b56B69c360E68a6faD",
                "covid_negative": "0xE2D8947E53EbCc8C15A6dADDF471E7e4105E5dDB",
                "zombie_detected": "0x89E6eC03b6f5686B86030c0677d6AAbF351fF48A"
            },
            "colorado": {
                "covid_positive": "0x479a0b609122335D1C023B088cAf4be9F438Ead1",
                "covid_negative": "0xb246E7B4e79e28a64E5d96057D31b05a15d41B30",
                "zombie_detected": "0x9c07E5b7BB33441bb671AE9E3A30C22Eb0b8d37D"
            },
            "connecticut": {
                "covid_positive": "0x6E929D2224D4fD1fa5822a7002F534662D43067B",
                "covid_negative": "0xf0c9C02B24C3F214bD3C971755d49Cff27FB1Fb6",
                "zombie_detected": "0x0378CaB573527c6084DA8AaD8bf0db5B26B5Bc64"
            },
            "delaware": {
                "covid_positive": "0xc4eA38C11223Cb54e884869E4387914830Fa0646",
                "covid_negative": "0x7BE26ef35D64543BFc5DDDba82b768012Dfe4188",
                "zombie_detected": "0x0A8c91293A037D6E63721dbb7c3ab79399D615B1"
            },
            "florida": {
                "covid_positive": "0xfEc8B893c753badE6692fA0B8873784149048F5f",
                "covid_negative": "0xEDa22c2038574c04eBF9E334E8d1eFF1E9B85dFe",
                "zombie_detected": "0xC9705a214Caf6059f4cB3c44AF27B16a7CFf64de"
            },
            "georgia": {
                "covid_positive": "0x13DeB466471cb7cB247E95C4dED543209E325aee",
                "covid_negative": "0xb31C59dcf6C2341B8542bF5475a3061317fb2287",
                "zombie_detected": "0xb4ea1D92ef6f2f865d40cA570dF8569AFA3df601"
            },
            "hawaii": {
                "covid_positive": "0x781aDB24F66030b5f47055DB357932cDd94B3454",
                "covid_negative": "0x7673093815eF3620Ba2f306dc50A37370B0c96AE",
                "zombie_detected": "0x90AAF9e23Af4126fA288Af5210D0d5496ae30ed0"
            },
            "idaho": {
                "covid_positive": "0x1a0194329A8e586d2deefb3409f2F91E0AD223fc",
                "covid_negative": "0x8AEBc6BC1271835aFF35fA179eD9fAFDcDDc2A65",
                "zombie_detected": "0xBf8CA067c17e2D06dE46D44d83E3Af8145dc5926"
            },
            "illinois": {
                "covid_positive": "0x1BA4BD75D4e97b2C65E6202Dfbc19F40489a41BE",
                "covid_negative": "0x494cd24620FD2E47e3dA75649F49A6d0C67D6CC9",
                "zombie_detected": "0xb87EFF49D86488E957eF80b48b7534b297f79E78"
            },
            "indiana": {
                "covid_positive": "0xcb5971C91C780Ef315960F02BA348Ccb129C6137",
                "covid_negative": "0xb4d869FEAaE0BE42E878038C7C79b541E6C766e1",
                "zombie_detected": "0xa6a1e60406329e7B40Aa51a2ea0DA31492493204"
            },
            "iowa": {
                "covid_positive": "0xe139a636247c4a1e102bba06e1aafd38bce79d14",
                "covid_negative": "0x03b5429c633de7f2753f51b9f2436cbc9f2cbc4c",
                "zombie_detected": "0x50bf3c08f60686cbfc0401fbad8e69f5d963fd09"
            },
            "kansas": {
                "covid_positive": "0x0b38f97c7f6a0c4bea4f1b1a9291abb199db406f",
                "covid_negative": "0x473312e61059d9d3bc2dd309a3007ce9cb7ab503",
                "zombie_detected": "0x4f853d435e77103e0e8abfcf159584ed5c37e738"
            },
            "kentucky": {
                "covid_positive": "0xd91809213bf5bd4a220c1f635204e39e1c8a4e62",
                "covid_negative": "0x6c66ad6df8d919e0fa4eaa0ba292eb63fa0e79b9",
                "zombie_detected": "0x569cc9158a43c806912a1a32340299ad34a2a068"
            },
            "louisiana": {
                "covid_positive": "0x4228879986dffb6c6beca3e3a0ae0d4300bf8f2e",
                "covid_negative": "0xddfd590a0cedb3271eafc2a21c46f2e3e3e4295e",
                "zombie_detected": "0xd3b861af016fbdb85f1170fbb7f3bf243ebf123b"
            },
            "maine": {
                "covid_positive": "0x7530b789ee25e5326b4cb2a66519484c8d68e365",
                "covid_negative": "0xbeced4a4d2ecd2f1e731433d0a4df4ae65f4faf0",
                "zombie_detected": "0x9606c13e3425526c6446fa411c139fc2847e85d1"
            },
            "maryland": {
                "covid_positive": "0x5de1729e41cbff43dd703dda42274f27b8762d21",
                "covid_negative": "0xa62d9f569ec5b78d7ed2a1569e4224cf4bc58cea",
                "zombie_detected": "0xdda5eeabba02835e26d2fa7a2972ad203191630d"
            },
            "massachusetts": {
                "covid_positive": "0xbb00f0b33b65e99b221a2307ef8c0373473c7bd4",
                "covid_negative": "0x493be57c53ddd4a24ccc9d95807a3b6546ff5012",
                "zombie_detected": "0x37014204a5a4fec3d820d8dba383c7c66870cb2a"
            },
            "michigan": {
                "covid_positive": "0x5a0582aeaec8c5929dd51ec402c5d23e37a9701c",
                "covid_negative": "0x3f8ece0ad65a99e17f3761155f028bcf5d9d67d8",
                "zombie_detected": "0xe6cc0bff24da16ddb7d71e87ea182136ec2d7793"
            },
            "minnesota": {
                "covid_positive": "0x130d1f1e5df958779e524e8a8a68c47d210b9850",
                "covid_negative": "0x3948cc8e1acc92a501b933b3b3c49b035aa1aeea",
                "zombie_detected": "0xe38878a3d358778c519f3b8993663b5193426e46"
            },
            "mississippi": {
                "covid_positive": "0x76a737ef20d195412ffc5b2b1d91d34a15beb546",
                "covid_negative": "0xe7e733cc690bd0766174014b4a0591a14fa2a2fd",
                "zombie_detected": "0xc7ef29e17fab53bf3cabf94977674c72a2885b60"
            },
            "missouri": {
                "covid_positive": "0xd98fe9a17540fe790655a25fefc4cf554e6629f5",
                "covid_negative": "0x6874516203e8d8027b370e199a04128b39038f02",
                "zombie_detected": "0x3de19ded866134df7d3ac47f6581ae0bd9d2b443"
            },
            "montana": {
                "covid_positive": "0x7387ae9a90977e574a3c01dcc1ea96d0a63656a1",
                "covid_negative": "0x8c02d5166d33e0b5fb0e61aae2d0c45e9152bf5d",
                "zombie_detected": "0x09a2e12b4bc003ab77a6e2e43c7a97ce2b73bfbb"
            },
            "nebraska": {
                "covid_positive": "0x7c075c37a038da8ee2876f350b224dd3175b5e2e",
                "covid_negative": "0x020f54dfbbd5fe1f61de4aca088e014d9a060a1b",
                "zombie_detected": "0xc7590d434a4be83434c6ca769f2c782bf5fe3ae6"
            },
            "nevada": {
                "covid_positive": "0xf8431976e3063e2ae84ca0c47cf9835b9a5f6411",
                "covid_negative": "0x415924e387dca98ec9e720572bbfe5249fdd99ad",
                "zombie_detected": "0x953170b8f4f252a6e03c92862374f36ab385bab0"
            },
            "new_hampshire": {
                "covid_positive": "0x73888e6dBD1739c2B08AfccD4AadE75504985ba5",
                "covid_negative": "0x264771aF0e6e152D05E708D5E16937e8d821dFD6",
                "zombie_detected": "0xbA6A7A8018Bea2472A8ABaB360aa949596CFe610"
            },
            "new_jersey": {
                "covid_positive": "0x31281cec9e02d4cfb24d28a82db9131f6842dae6",
                "covid_negative": "0x42bfc4a014948e3ae4bab1320de3556d73df9f8d",
                "zombie_detected": "0x34119cdbb942f9f40583266690a608a8c1eff5f1"
            },
            "new_mexico": {
                "covid_positive": "0x1dfb65144020edfeaeaa0a3cdb41a2b9ec391050",
                "covid_negative": "0xf6687523073eea7e8be7630ccab6c31cf0de8305",
                "zombie_detected": "0x18db4946e16df9b8c9138d0f92736543938de214"
            },
            "new_york": {
                "covid_positive": "0x06811e3d84c98b45bb53e9b5d8c728ca89a93941",
                "covid_negative": "0xda5f65ebbed3a1dfdfbc2b40cd35a91943bf7fb0",
                "zombie_detected": "0xe7e15a4975c4ac550ef3834f889fd554024eb419"
            },
            "north_carolina": {
                "covid_positive": "0x1076089a2f10fd194c6b1a46499e7672fce1a30a",
                "covid_negative": "0x0816aafcb0b681d6583e250c23be672da37293b1",
                "zombie_detected": "0x3738e9ef936333b861c05f5423a4d340c3dff6ff"
            },
            "north_dakota": {
                "covid_positive": "0x9d51623089a9eaf2bec158d813474dee71859359",
                "covid_negative": "0x9f3856e1d74d429b3af8d80191e532ac010cdcba",
                "zombie_detected": "0x7840b31bf09d1496883437078933533fa7415cbb"
            },
            "ohio": {
                "covid_positive": "0xfac7c3b105dfdb9468d0cf4ee2c089313c9151fe",
                "covid_negative": "0xa27eb69e14f34a42a168283be5840da429d2b4a5",
                "zombie_detected": "0x4744b0529df7fef6ae2639ff398801907fe64101"
            },
            "oklahoma": {
                "covid_positive": "0xc483a62e2affa34f2e17eb9b1fd9bb76f7e5ec33",
                "covid_negative": "0x6a5dfd5cc301a9953d6d978f3ec1db07473985fb",
                "zombie_detected": "0xe55b484d3605d749a40358a92d9dab822b577ef6"
            },
            "oregon": {
                "covid_positive": "0x6503d4ba481c27ff88130153efba6591249958a7",
                "covid_negative": "0x4a93733de23f89df9b12cd0eba45c33995265dcb",
                "zombie_detected": "0xbf155a77259617f60ab9b96e3e10bc2d0b5dc757"
            },
            "pennsylvania": {
                "covid_positive": "0xc0ebd8966f01b9c8c520a9e0fb78afdecb5227bc",
                "covid_negative": "0xef5e897deedd9432a5d3b6a182bd57b8ced7d7d8",
                "zombie_detected": "0xb80362c11916640c41ceedef253a0d1a2bed86d7"
            },
            "rhode_island": {
                "covid_positive": "0x0ae68d9dfbbb71f6cd2662e2ca8f0f976343cede",
                "covid_negative": "0x932d063bba76984beba09f4a889a58fc3d2e30c2",
                "zombie_detected": "0xd35e1ebc90b498df5aff4dc8b0cd27347f7aa54b"
            },
            "south_carolina": {
                "covid_positive": "0xf46c2f3ec5d57e506d0bff75f190e8b82ad49d68",
                "covid_negative": "0xf038efa146a4169688edcbe7efb8aa3a9b2961f9",
                "zombie_detected": "0x3f41b81fd68a0a28313f543c9ebc7b0df1a169ba"
            },
            "south_dakota": {
                "covid_positive": "0x891f6d9d34d12cc93dd035bb18f9b892abd01f4e",
                "covid_negative": "0x07f977d9739b6791e22a23c82bc925fc8cb268e4",
                "zombie_detected": "0x05d6716ac22281d7dec6c2a5020e2984fd57155a"
            },
            "tennessee": {
                "covid_positive": "0x3cdf2dda6598b3f395dd0f29e3c39679bea3d30c",
                "covid_negative": "0x48d5bd33dc62ccd9db057ed5f68a545bbe1d20f6",
                "zombie_detected": "0x4674eba57bd9d8b9249487eaa7d6fca9199c3771"
            },
            "texas": {
                "covid_positive": "0xdFAE3c64B7A362eFC794B1F76eeA89e6FA6517bf",
                "covid_negative": "0xb2DFF07fa4CaD2825838E45A96c2F24141f536DA",
                "zombie_detected": "0x7781c6F9626E13b950e932C231b3CaF5cC7aD9EC"
            },
            "utah": {
                "covid_positive": "0x0011561d441f8028eae7444c90b66dd3e21b0844",
                "covid_negative": "0xa17a85361285625110853692df94639e050b4f60",
                "zombie_detected": "0x8991bcc4e1d3a13c17522220991591193f031185"
            },
            "vermont": {
                "covid_positive": "0x5765ea52b2d4c684977e1055c598c0fcf41c8e09",
                "covid_negative": "0xa06cf407e7689d9e787f84a51966dfe4cbf9af25",
                "zombie_detected": "0x131759bac5880dcaf31715838d252f167a3bac86"
            },
            "virginia": {
                "covid_positive": "0x694767d90493d065c8e18d83b3929d08512306b8",
                "covid_negative": "0xd2f14e17bc8d60c6e002b5246246a4083ca8885f",
                "zombie_detected": "0x0adaae4d8437041c9a9303bc750cdc66fddd6308"
            },
            "washington": {
                "covid_positive": "0x05fe02325e494f28428ee9b6c115a013e5229fae",
                "covid_negative": "0x130ad1a91cceb99350a914cb8bda6ed38011376c",
                "zombie_detected": "0xb373dd754f8b36c2bbf71d339b4aea8b144da83d"
            },
            "west_virginia": {
                "covid_positive": "0x27756576d737dfa3d6b24b0d9e4219fadffde894",
                "covid_negative": "0xdeb3af88c84b3f4d88f3c18d264aba9211379141",
                "zombie_detected": "0xa61d4a9e0cd80709bb618ec566dcbc9ba8e7605d"
            },
            "wisconsin": {
                "covid_positive": "0x17d9c0300245fabe38806b80c64b31a62757723c",
                "covid_negative": "0x7cd411c85024fceaa739ed90d940ee064f3ec1a4",
                "zombie_detected": "0x92b62279f7d80cd5a3e860316d4d2b06897235c7"
            },
            "wyoming": {
                "covid_positive": "0x4c13a9918d03b827285fd6064030863f485ea64a",
                "covid_negative": "0x894590655623dc22f13897e4a786ebb9a152e543",
                "zombie_detected": "0xb22b9d01f3ed5f52ca1b723b8cd2aad783c947dc"
            }
        },
        
        # International locations
        "international": {
            "canada": {
                "covid_positive": "0x21f10b78b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0x4ea0a683b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0x4ea0a683b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "mexico": {
                "covid_positive": "0x29a20ba2b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0x83b1c2c9b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0x83b1c2c9b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "united_kingdom": {
                "covid_positive": "0x73fa5543b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0x71615b89b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0x71615b89b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "france": {
                "covid_positive": "0x9b573323b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0xb506e57bb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0xb506e57bb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "germany": {
                "covid_positive": "0x200cd44cb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0x3cbc24b8b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0x3cbc24b8b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "italy": {
                "covid_positive": "0x7e5e5d9fb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0xb7cecac7b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0xb7cecac7b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "spain": {
                "covid_positive": "0xdf3f7826b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0xa2ea172fb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0xa2ea172fb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "japan": {
                "covid_positive": "0xf12e8b5cb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0xa8d5fcf4b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0xa8d5fcf4b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "south_korea": {
                "covid_positive": "0x05c9738eb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0x5d622046b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0x5d622046b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            },
            "australia": {
                "covid_positive": "0x46118edfb4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "covid_negative": "0x0aa6a5d8b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4",
                "zombie_detected": "0x0aa6a5d8b4b7b3c6b5b9e6b4b5b9e6b4b5b9e6b4"
            }
        }
    }
    
    def __init__(self, config_file: Optional[str] = None, network: str = "polygon_amoy"):
        """Initialize geographic configuration."""
        if config_file:
            load_dotenv(config_file)
        else:
            load_dotenv()
        
        # Load network configuration
        self.network_name = os.getenv("NETWORK", network)
        self.network_config = NetworkConfig.get_network(self.network_name)
        
        self.addresses = self._flatten_addresses()
        self.rpc_url = os.getenv("RPC_URL", self.network_config["rpc_url"])
        self.chain_id = int(os.getenv("CHAIN_ID", str(self.network_config["chain_id"])))
        
    def _flatten_addresses(self) -> Dict[str, str]:
        """Flatten geographic addresses for backward compatibility."""
        addresses = {}
        
        # Add global addresses
        for disease_type, address in self.GEOGRAPHIC_ADDRESSES["global"].items():
            validated_address = self._validate_address(address, f"global.{disease_type}")
            if validated_address:
                addresses[disease_type] = validated_address
        
        # Add state addresses with state prefix
        for state, state_addresses in self.GEOGRAPHIC_ADDRESSES["us_states"].items():
            for disease_type, address in state_addresses.items():
                key = f"{state}_{disease_type}"
                validated_address = self._validate_address(address, key)
                if validated_address:
                    addresses[key] = validated_address
        
        # Add international addresses with country prefix
        for country, country_addresses in self.GEOGRAPHIC_ADDRESSES["international"].items():
            for disease_type, address in country_addresses.items():
                key = f"{country}_{disease_type}"
                validated_address = self._validate_address(address, key)
                if validated_address:
                    addresses[key] = validated_address
        
        return addresses
    
    def _validate_address(self, address: str, context: str) -> Optional[str]:
        """Validate and checksum an Ethereum address."""
        try:
            # Check if it's a valid address format
            if not address or not address.startswith('0x') or len(address) != 42:
                print(f"⚠️ Invalid address format for {context}: {address}")
                return None
            
            # Convert to checksum address
            checksum_address = Web3.to_checksum_address(address)
            return checksum_address
        except ValueError as e:
            print(f"⚠️ Invalid address for {context}: {address} - {e}")
            return None
    
    def get_state_addresses(self, state: str) -> Dict[str, str]:
        """Get all addresses for a specific state."""
        return self.GEOGRAPHIC_ADDRESSES["us_states"].get(state, {})
    
    def get_international_addresses(self, country: str) -> Dict[str, str]:
        """Get all addresses for a specific country."""
        return self.GEOGRAPHIC_ADDRESSES["international"].get(country, {})
    
    def get_all_states(self) -> list:
        """Get list of all US states."""
        return list(self.GEOGRAPHIC_ADDRESSES["us_states"].keys())
    
    def get_all_countries(self) -> list:
        """Get list of all international countries."""
        return list(self.GEOGRAPHIC_ADDRESSES["international"].keys())
    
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
    
    def get_address(self, disease_type: str) -> str:
        """Get CDC address for a specific disease type."""
        if disease_type not in self.addresses:
            raise ValueError(f"Unknown disease type: {disease_type}. Available: {list(self.addresses.keys())}")
        
        return self.addresses[disease_type]
    
    def list_disease_types(self) -> list:
        """List all available disease types."""
        return list(self.addresses.keys())
    
    def get_network_info(self) -> Dict:
        """Get full network configuration."""
        return self.network_config.copy()
    
    def __str__(self):
        """String representation of configuration."""
        return f"GeographicConfig(network={self.network_name}, chain_id={self.chain_id}, addresses={len(self.addresses)})"