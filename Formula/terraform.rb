class Terraform < Formula
  desc "Terraform"
  homepage "https://www.terraform.io/"
  version "1.17.3"

  if OS.mac? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/terraform/1.17.3/terraform_1.17.3_darwin_amd64.zip"
    sha256 "f5dc415ff9368b0856f3c97c90191bf4715f9f9cfcbd6e9c9926515cd1f9f2c4"
  end

  if OS.mac? && Hardware::CPU.arm?
    url "https://hashicorp-releases.yandexcloud.net/terraform/1.17.3/terraform_1.17.3_darwin_arm64.zip"
    sha256 "1ec818694f4905a016f34daf131ea6e8a058d1c8fb031eca3b63a19d1f22d184"
  end

  if OS.linux? && Hardware::CPU.intel?
    url "https://hashicorp-releases.yandexcloud.net/terraform/1.17.3/terraform_1.17.3_linux_amd64.zip"
    sha256 "c020da3e2b9e6ab1484119034bfe4233aa2b1669fc10e2455edded020ccd0510"
  end

  if OS.linux? && Hardware::CPU.arm? && !Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/terraform/1.17.3/terraform_1.17.3_linux_arm.zip"
    sha256 "b15cf5293c9570ceb7522383701060e226280b9536f8b97a1449a70e234c5ac8"
  end

  if OS.linux? && Hardware::CPU.arm? && Hardware::CPU.is_64_bit?
    url "https://hashicorp-releases.yandexcloud.net/terraform/1.17.3/terraform_1.17.3_linux_arm64.zip"
    sha256 "f776c79bfd8ab9c2ddef36a2a2c27b8b44f9cd0ab56f7e6ce1e39e5884a985db"
  end

  conflicts_with "terraform"

  def install
    bin.install "terraform"
  end

  test do
    system "#{bin}/terraform --version"
  end
end