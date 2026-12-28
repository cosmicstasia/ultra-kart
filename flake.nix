{
  description = "Development shell for Ultra Kart";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      pkgs = nixpkgs.legacyPackages.x86_64-linux;
      # Loaded by name while the game runs, so the linker does not find them.
      runtime = with pkgs; [
        vulkan-loader
        libxkbcommon
        wayland
        libx11
        libxcursor
        libxi
        libxrandr
      ];
    in
    {
      devShells.x86_64-linux.default = pkgs.mkShell {
        nativeBuildInputs = with pkgs; [
          pkg-config
          rustc
          cargo
          clippy
          rustfmt
          rust-analyzer
        ];
        buildInputs = [
          pkgs.alsa-lib
          pkgs.udev
        ]
        ++ runtime;
        LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath runtime;
      };
    };
}
