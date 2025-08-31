#!/usr/bin/env python3
"""
EpiChain CLI - Command line interface for blockchain disease reporting.
"""

import click
import os
import json
from colorama import init, Fore, Style
from dotenv import load_dotenv

from epichain import LabWallet, DiseaseReporter, CDCConfig
from epichain.config import NetworkConfig
from epichain.faucet import MultiNetworkFaucet

# Initialize colorama for cross-platform colored output
init()

@click.group()
@click.option('--config', help='Path to configuration file')
@click.option('--network', default='polygon_amoy', help='Blockchain network to use', 
              type=click.Choice(['ethereum_sepolia', 'polygon_amoy', 'polygon_mumbai', 'polygon_mainnet', 'bsc_testnet']))
@click.pass_context
def cli(ctx, config, network):
    """EpiChain - Blockchain Disease Reporting System."""
    ctx.ensure_object(dict)
    
    # Load configuration
    if config:
        load_dotenv(config)
    else:
        load_dotenv()
    
    ctx.obj['config_file'] = config
    ctx.obj['network'] = network


@cli.command()
@click.option('--save-to', help='Save wallet to file')
@click.option('--password', help='Password for encrypted wallet file')
@click.pass_context
def create_wallet(ctx, save_to, password):
    """Create a new lab wallet."""
    network = ctx.obj['network']
    network_config = NetworkConfig.get_network(network)
    
    click.echo(f"{Fore.BLUE}🔑 Creating new lab wallet...{Style.RESET_ALL}")
    click.echo(f"   Network: {network_config['name']}")
    
    # Create new wallet
    config = CDCConfig(network=network)
    wallet = LabWallet.create_new_wallet(rpc_url=config.rpc_url)
    
    click.echo(f"{Fore.GREEN}✅ Wallet created successfully!{Style.RESET_ALL}")
    click.echo(f"   Address: {wallet.address}")
    click.echo(f"   Network: {network_config['name']} (Chain ID: {network_config['chain_id']})")
    
    # Try to get balance, but don't fail if RPC is down
    try:
        balance = wallet.get_balance()
        click.echo(f"   Balance: {balance:.6f} {network_config['currency']}")
    except Exception as e:
        click.echo(f"   Balance: Unable to check (RPC temporarily unavailable)")
        click.echo(f"   Note: Use 'wallet-info' command later to check balance")
    
    if save_to:
        wallet.save_to_file(save_to, password)
        click.echo(f"   Saved to: {save_to}")
    
    click.echo(f"\n{Fore.YELLOW}⚠️  Important:{Style.RESET_ALL}")
    click.echo(f"   Private Key: {wallet.private_key}")
    click.echo(f"   {Fore.RED}Keep this private key secure and never share it!{Style.RESET_ALL}")


@cli.command()
@click.option('--wallet-file', help='Wallet file to load')
@click.option('--password', help='Password for encrypted wallet')
@click.option('--private-key', help='Private key (alternative to wallet file)')
@click.pass_context
def wallet_info(ctx, wallet_file, password, private_key):
    """Show wallet information and balance."""
    try:
        network = ctx.obj['network']
        config = CDCConfig(network=network)
        
        if wallet_file:
            wallet = LabWallet.load_from_file(wallet_file, password)
        elif private_key:
            wallet = LabWallet.from_private_key(private_key)
        else:
            private_key = os.getenv('LAB_PRIVATE_KEY')
            if not private_key:
                click.echo(f"{Fore.RED}❌ No wallet specified. Use --wallet-file, --private-key, or set LAB_PRIVATE_KEY{Style.RESET_ALL}")
                return
            wallet = LabWallet.from_private_key(private_key)
        
        click.echo(f"{Fore.BLUE}💼 Wallet Information{Style.RESET_ALL}")
        click.echo(f"   Address: {wallet.address}")
        click.echo(f"   Balance: {wallet.get_balance():.6f} {config.currency}")
        click.echo(f"   Network: {wallet.rpc_url}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}❌ Error loading wallet: {e}{Style.RESET_ALL}")


@cli.command()
@click.option('--address', help='Wallet address to fund')
@click.option('--faucet', help='Specific faucet to use')
@click.option('--monitor', is_flag=True, help='Monitor balance for changes')
@click.pass_context
def request_funds(ctx, address, faucet, monitor):
    """Request testnet tokens from a faucet."""
    network = ctx.obj['network']
    network_config = NetworkConfig.get_network(network)
    
    if not address:
        # Try to get address from environment
        private_key = os.getenv('LAB_PRIVATE_KEY')
        if private_key:
            config = CDCConfig(network=network)
            network_info = config.get_network_info()
            rpc_fallbacks = network_info.get("rpc_fallbacks", [])
            wallet = LabWallet.from_private_key(private_key, config.rpc_url, rpc_fallbacks)
            address = wallet.address
        else:
            click.echo(f"{Fore.RED}❌ No address specified. Use --address or set LAB_PRIVATE_KEY{Style.RESET_ALL}")
            return
    
    faucet_client = MultiNetworkFaucet()
    
    if monitor and 'wallet' in locals():
        initial_balance = wallet.get_balance()
        result = faucet_client.request_tokens(address, network, faucet)
        click.echo(f"{Fore.BLUE}🚰 Faucet request initiated...{Style.RESET_ALL}")
        
        # Monitor for balance increase
        success = faucet_client.check_balance_increase(wallet, initial_balance)
        if success:
            click.echo(f"{Fore.GREEN}✅ Funds received successfully!{Style.RESET_ALL}")
        else:
            click.echo(f"{Fore.YELLOW}⏰ Monitoring timed out. Check manually.{Style.RESET_ALL}")
    else:
        result = faucet_client.request_tokens(address, network, faucet)
        click.echo(f"{Fore.BLUE}🚰 Faucet instructions provided above{Style.RESET_ALL}")


@cli.command()
@click.argument('disease_type')
@click.option('--value', default=0.0001, help='Token value to send (default: 0.0001)')
@click.option('--data', help='Optional hex data to include')
@click.option('--wait', is_flag=True, help='Wait for transaction confirmation')
@click.option('--yes', '-y', is_flag=True, help='Skip confirmation prompt')
@click.pass_context
def report(ctx, disease_type, value, data, wait, yes):
    """Send a disease report to CDC address."""
    network = ctx.obj['network']
    network_config = NetworkConfig.get_network(network)
    
    try:
        # Load wallet and config
        private_key = os.getenv('LAB_PRIVATE_KEY')
        if not private_key:
            click.echo(f"{Fore.RED}❌ No private key found. Set LAB_PRIVATE_KEY environment variable{Style.RESET_ALL}")
            return
        
        config = CDCConfig(network=network)
        network_config = config.get_network_info()
        rpc_fallbacks = network_config.get("rpc_fallbacks", [])
        wallet = LabWallet.from_private_key(private_key, config.rpc_url, rpc_fallbacks)
        reporter = DiseaseReporter(wallet, config)
        
        # Check if disease type is valid
        if disease_type not in config.list_disease_types():
            click.echo(f"{Fore.RED}❌ Unknown disease type: {disease_type}{Style.RESET_ALL}")
            click.echo(f"   Available: {', '.join(config.list_disease_types())}")
            return
        
        # Show transaction details
        cdc_address = config.get_address(disease_type)
        click.echo(f"{Fore.BLUE}📤 Sending disease report...{Style.RESET_ALL}")
        click.echo(f"   Network: {network_config['name']}")
        click.echo(f"   Disease: {disease_type}")
        click.echo(f"   CDC Address: {cdc_address}")
        click.echo(f"   Value: {value} {network_config['currency']}")
        click.echo(f"   From: {wallet.address}")
        
        # Estimate gas cost
        try:
            gas_info = reporter.estimate_gas_cost(disease_type, data or "")
            click.echo(f"   Estimated Gas Cost: {gas_info['cost_eth']:.6f} {network_config['currency']}")
            click.echo(f"   Cost Estimate: {network_config['cost_estimate']}")
        except Exception as e:
            click.echo(f"   Gas estimation failed: {e}")
            click.echo(f"   Cost Estimate: {network_config['cost_estimate']}")
        
        # Confirm before sending (unless --yes flag is used)
        if not yes and not click.confirm("Send this report?"):
            click.echo("❌ Report cancelled.")
            return
        
        # Send the report
        tx_hash = reporter.send_report(disease_type, value, data or "")
        click.echo(f"{Fore.GREEN}✅ Report sent!{Style.RESET_ALL}")
        click.echo(f"   Transaction Hash: {tx_hash}")
        
        if wait:
            click.echo(f"{Fore.BLUE}⏳ Waiting for confirmation...{Style.RESET_ALL}")
            receipt = reporter.get_transaction_receipt(tx_hash)
            if receipt['status'] == 1:
                click.echo(f"{Fore.GREEN}✅ Transaction confirmed!{Style.RESET_ALL}")
                click.echo(f"   Block: {receipt['blockNumber']}")
                click.echo(f"   Gas Used: {receipt['gasUsed']}")
            else:
                click.echo(f"{Fore.RED}❌ Transaction failed!{Style.RESET_ALL}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}❌ Error sending report: {e}{Style.RESET_ALL}")


@cli.command()
@click.argument('disease_type', required=False)
@click.pass_context
def dashboard(ctx, disease_type):
    """Show CDC dashboard with report counts."""
    network = ctx.obj['network']
    network_config = NetworkConfig.get_network(network)
    
    try:
        config = CDCConfig(network=network)
        
        # Use dummy wallet for balance checking (no transactions)
        network_info = config.get_network_info()
        rpc_fallbacks = network_info.get("rpc_fallbacks", [])
        dummy_wallet = LabWallet.create_new_wallet()
        dummy_wallet.rpc_fallbacks = rpc_fallbacks
        dummy_wallet.w3 = dummy_wallet._connect_to_rpc()
        reporter = DiseaseReporter(dummy_wallet, config)
        
        click.echo(f"{Fore.GREEN}🏥 CDC Disease Reporting Dashboard{Style.RESET_ALL}")
        click.echo(f"   Network: {network_config['name']} (Chain ID: {config.chain_id})")
        click.echo(f"   Currency: {network_config['currency']}")
        click.echo(f"   Cost Estimate: {network_config['cost_estimate']}")
        click.echo()
        
        diseases_to_show = [disease_type] if disease_type else config.list_disease_types()
        
        for disease in diseases_to_show:
            try:
                cdc_address = config.get_address(disease)
                balance = reporter.check_cdc_balance(disease)
                report_count = reporter.get_report_count(disease)
                
                click.echo(f"📊 {disease.upper()}")
                click.echo(f"   CDC Address: {cdc_address}")
                click.echo(f"   Total Balance: {balance:.6f} {network_config['currency']}")
                click.echo(f"   Estimated Reports: {report_count}")
                click.echo()
                
            except Exception as e:
                click.echo(f"❌ Error checking {disease}: {e}")
        
    except Exception as e:
        click.echo(f"{Fore.RED}❌ Error loading dashboard: {e}{Style.RESET_ALL}")


@cli.command()
@click.pass_context
def list_diseases(ctx):
    """List all available disease types."""
    network = ctx.obj['network']
    config = CDCConfig(network=network)
    network_config = NetworkConfig.get_network(network)
    
    click.echo(f"{Fore.BLUE}🦠 Available Disease Types:{Style.RESET_ALL}")
    click.echo(f"   Network: {network_config['name']}")
    click.echo()
    for disease in config.list_disease_types():
        address = config.get_address(disease)
        click.echo(f"   {disease} -> {address}")


@cli.command()
def networks():
    """List all available blockchain networks."""
    click.echo(f"{Fore.BLUE}🌐 Available Networks:{Style.RESET_ALL}")
    click.echo()
    
    for network_name in NetworkConfig.list_networks():
        network = NetworkConfig.get_network(network_name)
        click.echo(f"📡 {network_name}")
        click.echo(f"   Name: {network['name']}")
        click.echo(f"   Chain ID: {network['chain_id']}")
        click.echo(f"   Currency: {network['currency']}")
        click.echo(f"   Cost: {network['cost_estimate']}")
        click.echo(f"   Explorer: {network['explorer']}")
        if network['faucets']:
            click.echo(f"   Faucets: {len(network['faucets'])} available")
        click.echo()


if __name__ == '__main__':
    cli()
