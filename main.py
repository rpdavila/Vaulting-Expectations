import argparse
import os
import sys

from azure.core.exceptions import HttpResponseError, ResourceNotFoundError
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

DEFAULT_VAULT_URL = "https://myvaultisthebest.vault.azure.net/"


def get_vault_url() -> str:
    vault_url = (
        os.environ.get("KEYVAULT_URL")
        or os.environ.get("AZURE_KEYVAULT_URL")
        or DEFAULT_VAULT_URL
    )
    return vault_url.rstrip("/")


def create_client(vault_url: str) -> SecretClient:
    credential = DefaultAzureCredential()
    return SecretClient(vault_url=vault_url, credential=credential)


def list_secrets(client: SecretClient) -> None:
    print(f"Secrets in {client.vault_url}:\n")
    found = False
    for secret in client.list_properties_of_secrets():
        found = True
        enabled = "enabled" if secret.enabled else "disabled"
        print(f"  {secret.name} ({enabled})")

    if not found:
        print("  (no secrets found)")


def view_secret(client: SecretClient, name: str) -> None:
    secret = client.get_secret(name)
    print(f"Name:  {secret.name}")
    print(f"Value: {secret.value}")


def view_all_secrets(client: SecretClient) -> None:
    print(f"Secrets in {client.vault_url}:\n")
    found = False
    for properties in client.list_properties_of_secrets():
        found = True
        secret = client.get_secret(properties.name)
        print(f"{secret.name}: {secret.value}")

    if not found:
        print("(no secrets found)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="View secrets from an Azure Key Vault."
    )
    parser.add_argument(
        "name",
        nargs="?",
        help="Name of a specific secret to retrieve",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Retrieve values for all secrets in the vault",
    )
    args = parser.parse_args()

    vault_url = get_vault_url()
    client = create_client(vault_url)

    try:
        if args.name:
            view_secret(client, args.name)
        elif args.all:
            view_all_secrets(client)
        else:
            list_secrets(client)
    except ResourceNotFoundError as error:
        if args.name:
            print(f"Secret '{args.name}' was not found.")
        else:
            print(f"Resource not found: {error.message}")
        sys.exit(1)
    except HttpResponseError as error:
        print(f"Key Vault request failed: {error.message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
