# Template for Formula/rc-profiler-rust.rb. scripts/update_formula.py creates the formula from it
# when the first release is published, and from then on edits only the version and checksums in place.
class RcProfilerRust < Formula
  desc "Runtime Conditions profiler for Rust codebases"
  homepage "https://github.com/runtimeconditions/rust-rc-profiler"
  version "0.1.0"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_darwin_arm64.tar.gz"
      sha256 "c164f82f8607144025d49b4cd12eb577d6b4b91f741b2dabd50c44535f83b444"
    end
    on_intel do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_darwin_amd64.tar.gz"
      sha256 "dcaff8b33064808191dcf2a5576dc34701c55633742e9c9419b9ab0d4992b94f"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_linux_arm64.tar.gz"
      sha256 "ae9ce01673c4dae07cb8a05ac729da6e32aa654932c3ab44a4beaa992d7ac94f"
    end
    on_intel do
      url "https://github.com/runtimeconditions/rust-rc-profiler/releases/download/v#{version}/rc-profiler-rust_#{version}_linux_amd64.tar.gz"
      sha256 "0c19140a5861971269be8701e399ced3316539c4ec52f98e28d7395b82390dce"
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
