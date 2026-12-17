# Template for Formula/rc-profiler-rust.rb. scripts/update_formula.py creates the formula from it
# when the first release is published, and from then on edits only the version and checksums in place.
class RcProfilerRust < Formula
  desc "Runtime Conditions profiler for Rust codebases"
  homepage "https://github.com/runtimeconditions/rust-rc-profiler"
  version "0.0.0"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_darwin_arm64.tar.gz"
      sha256 "0000000000000000000000000000000000000000000000000000000000000000"
    end
    on_intel do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_darwin_amd64.tar.gz"
      sha256 "0000000000000000000000000000000000000000000000000000000000000000"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_linux_arm64.tar.gz"
      sha256 "0000000000000000000000000000000000000000000000000000000000000000"
    end
    on_intel do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_linux_amd64.tar.gz"
      sha256 "0000000000000000000000000000000000000000000000000000000000000000"
    end
  end

  # The profiler runs cargo from the user's own Rust toolchain (rustup or a system Rust), so the
  # formula does not install one.
  def install
    bin.install "rc-profiler-rust"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/rc-profiler-rust --version")
  end
end
