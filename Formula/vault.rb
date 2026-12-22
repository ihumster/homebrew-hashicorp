class Vault < Formula
  desc "Vault"
  homepage "https://www.vaultproject.io"
  version "2.2.3"

  if OS.mac? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/vault/2.2.3/vault_2.2.3_darwin_amd64.zip"
    sha256 "6325de220c11acb339bf45d314e03b40cd4aaf3dd9a7cbe1892e6fc439ec85da"
  end

  if OS.mac? && Hardware::CPU.arm?
    url "https://hashicorp-releases.yandexcloud.net/vault/2.2.3/vault_2.2.3_darwin_arm64.zip"
    sha256 "445baece1ce189f415bddfd266b69698163ed8aa7168a530d6d20bf4ebf8fffe"
  end

  if OS.linux? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/vault/2.2.3/vault_2.2.3_linux_amd64.zip"
    sha256 "20510e55f84c231b78d216539fa0fc8e0116ce1e67ddd6b0f6d57eb730fc3216"
  end

  if OS.linux? && Hardware::CPU.arm? && Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/vault/2.2.3/vault_2.2.3_linux_arm64.zip"
    sha256 "1bb6a68dfd5fb237048c5214efd47456b91ab77783cadcf6e7f71495b5ed5eef"
  end

  conflicts_with "vault"

  def install
    bin.install "vault"
  end

  service do
    run [bin/"vault", "server", "-dev"]
    keep_alive successful_exit: false
    working_dir var
    log_path var/"log/vault.log"
    error_log_path var/"log/vault.log"
  end
  test do
    system "#{bin}/vault --version"
  end
end