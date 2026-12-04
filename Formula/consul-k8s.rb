class ConsulK8s < Formula
  desc "Consul K8s"
  homepage "https://github.com/hashicorp/consul-k8s"
  version "2.1.1"

  if OS.mac? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/consul-k8s/2.1.1/consul-k8s_2.1.1_darwin_amd64.zip"
    sha256 "395b1ace56b99c551e983b58f084d3a818a02acdb6a32aff6df4010e6038773d"
  end

  if OS.mac? && Hardware::CPU.arm?
    url "https://hashicorp-releases.yandexcloud.net/consul-k8s/2.1.1/consul-k8s_2.1.1_darwin_arm64.zip"
    sha256 "0eebbadf264f72c6114a8661af3c4901cd38793d225fd1ac77e14034f2733c4c"
  end

  if OS.linux? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/consul-k8s/2.1.1/consul-k8s_2.1.1_linux_amd64.zip"
    sha256 "558eb215677d3fc9c20a09339dfd613c38723dd62a9deb4d9697abc42ef12315"
  end

  if OS.linux? && Hardware::CPU.arm? && !Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/consul-k8s/2.1.1/consul-k8s_2.1.1_linux_arm.zip"
    sha256 "2aaedf4c7603167e9c58cb2d453b0d942d3cd3bf252ea3a26b4c04453793d6a8"
  end

  if OS.linux? && Hardware::CPU.arm? && Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/consul-k8s/2.1.1/consul-k8s_2.1.1_linux_arm64.zip"
    sha256 "1740eacc618f7ebe2121e6d9af7e3b361e39543ac18aa16c6dfb49e541c728b5"
  end

  conflicts_with "consul-k8s"

  def install
    bin.install "consul-k8s"
  end

  test do
    system "#{bin}/consul-k8s --version"
  end
end