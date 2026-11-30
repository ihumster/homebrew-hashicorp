class ConsulDataplane < Formula
  desc "Consul Dataplane"
  homepage "https://github.com/hashicorp/consul-dataplane"
  version "1.8.19"

  if OS.mac? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/consul-dataplane/1.8.19/consul-dataplane_1.8.19_darwin_amd64.zip"
    sha256 "800ae9a24c70a82ee9d858dc0987c1b57552904544452aae0e4ffe2b626ae03a"
  end

  if OS.mac? && Hardware::CPU.arm?
    url "https://hashicorp-releases.yandexcloud.net/consul-dataplane/1.8.19/consul-dataplane_1.8.19_darwin_arm64.zip"
    sha256 "f647914aab22fc1b830eec4b3c700eebfd9384abc7f374f6bc241e1e17656369"
  end

  if OS.linux? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/consul-dataplane/1.8.19/consul-dataplane_1.8.19_linux_amd64.zip"
    sha256 "2104bfcc610b76f65fa1a83ee235e3b8b7e1e8e062a4165b48145319baa5f8fe"
  end

  if OS.linux? && Hardware::CPU.arm? && !Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/consul-dataplane/1.8.19/consul-dataplane_1.8.19_linux_arm.zip"
    sha256 "f8823723fe15271e26fd49ce6c735f7bfb0606d1eee72faa317a2937a4e762da"
  end

  if OS.linux? && Hardware::CPU.arm? && Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/consul-dataplane/1.8.19/consul-dataplane_1.8.19_linux_arm64.zip"
    sha256 "f3cce3e69b9c248b840894d09bed550997015f929b7bb5fd441f09ea72ec0325"
  end

  depends_on "envoy" => :recommended
  conflicts_with "consul-dataplane"

  def install
    bin.install "consul-dataplane"
  end

  test do
    system "#{bin}/consul-dataplane --version"
  end
end