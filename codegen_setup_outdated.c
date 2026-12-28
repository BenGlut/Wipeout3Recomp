/* An update unpacked over an older folder must rebuild: copy the four parts below into your codegen_setup.c (nothing names a game; the
 * names come from kCodegenConfig). Written for Crash 3 0.3.0 (its commit fc57b21).
 * Measured on macOS arm64 (Mac mini), 0.3.0 kit over a built 0.2.0 folder: the setup window opens with the reason, the build gives 0.3.0,
 * the second start goes straight to the game, save, settings and the player's own pack stay, a build stopped half way asks again, a new
 * folder shows no message. Windows: compiled with mingw only. Linux: not tried.
 * compile_all_again: from GTA 0.6.2 (its commit f967890), proved on macOS arm64 over a public 0.6.1 whose objects were newer than the kit's
 * files: program and overlay_toolchain as in a fresh install of the same zip, also when the old tool had another codegen hash; without it the
 * old program and the old tool stayed. It costs one full build at each update (147 s instead of 31 s on a Mac mini M6).
 * To test yours: old kit built in a folder, new kit unzipped over it, start the root program, read "codegen_setup:" in its output. */

/* 1. Includes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#if defined(_WIN32)
#include <windows.h>
#elif defined(__APPLE__)
#include <mach-o/dyld.h>
#else
#include <unistd.h>
#endif

/* 2. The function, between kCodegenConfig and psx_game_codegen_setup_apply. */
/* --- A new version unpacked over an older folder ------------------------------------------------------------------------------------
 * The setup exe forwards to build-release/ as soon as generated code is there, whatever version built it: the player keeps the old game
 * and nothing says so. The build writes its version to <build dir>/psx_game_version.txt. When that differs from the folder's VERSION, or
 * the game program is older than that file (an update whose build stopped half way), the force-setup variable is set, so the setup window
 * opens and asks for Generate & rebuild. Saves and mods are not touched. Nothing below belongs to one game: the names come from the
 * config. To be proposed to the engine's host; until then, copy it as it is. */
static char s_update_note[200];

#if !defined(PSX_HAS_GAME_DISPATCH)
static int self_folder(char* out, size_t cap) {
    char* cut;
#if defined(_WIN32)
    DWORD n = GetModuleFileNameA(NULL, out, (DWORD)cap);
    if (n == 0 || n >= cap) return 0;
#elif defined(__APPLE__)
    uint32_t n = (uint32_t)cap;
    if (_NSGetExecutablePath(out, &n) != 0) return 0;
#else
    ssize_t n = readlink("/proc/self/exe", out, cap - 1);
    if (n <= 0) return 0;
    out[n] = '\0';
#endif
    cut = strrchr(out, '/');
#if defined(_WIN32)
    if (strrchr(out, '\\') > cut) cut = strrchr(out, '\\');
#endif
    if (!cut) return 0;
    *cut = '\0';
    return 1;
}

static int first_word(const char* path, char* out) {   /* out holds 32 bytes */
    FILE* f = fopen(path, "r");
    int ok;
    if (!f) return 0;
    ok = fscanf(f, "%31s", out) == 1;
    fclose(f);
    return ok;
}

/* Ninja compares file dates. The files of a zip keep the date of the kit, so a game installed after the new kit was made has objects newer
 * than the new sources: nothing is compiled, the build says success and the old engine goes on under the new version's name. Without its
 * two state files Ninja compiles everything again. No object, no save and no program is deleted: the old game still starts. */
static void compile_all_again(const char* build_dir) {
    static const char* const names[] = { ".ninja_log", ".ninja_deps" };
    char path[1400];
    size_t i;
    for (i = 0; i < sizeof(names) / sizeof(names[0]); i++) {
        snprintf(path, sizeof(path), "%s/%s", build_dir, names[i]);
        remove(path);
    }
}

static void force_setup_if_outdated(const PsxrecompCodegenHostConfig* cfg) {
    char root[1100], build[1200], path[1400], want[32], have[32];
    struct stat exe, stamp;
    const char* env = getenv(cfg->project_root_env);
    if (env && env[0]) snprintf(root, sizeof(root), "%s", env);
    else if (!self_folder(root, sizeof(root))) return;
    snprintf(path, sizeof(path), "%s/VERSION", root);
    if (!first_word(path, want)) return;               /* never keep a player out over an unreadable VERSION */
    env = getenv(cfg->build_dir_env);
    if (env && env[0]) snprintf(build, sizeof(build), "%s", env);
    else snprintf(build, sizeof(build), "%s/%s", root, cfg->build_dir_name);
#if defined(_WIN32)
    snprintf(path, sizeof(path), "%s/%s.exe", build, cfg->exe_basename);
#else
    snprintf(path, sizeof(path), "%s/%s", build, cfg->exe_basename);
#endif
    if (stat(path, &exe) != 0) return;                 /* nothing built yet: the usual first setup */
    snprintf(path, sizeof(path), "%s/psx_game_version.txt", build);
    if (!first_word(path, have)) have[0] = '\0';
    if (strcmp(have, want) == 0 && (stat(path, &stamp) != 0 || difftime(stamp.st_mtime, exe.st_mtime) < 300.0))
        return;
    if (strcmp(have, want) != 0) {                     /* not when an update stopped half way: that build goes on where it was */
        compile_all_again(build);
        snprintf(path, sizeof(path), "%s/psxrecomp/recompiler/build", root);
        compile_all_again(path);
    }
    if (have[0] && strcmp(have, want) != 0)
        snprintf(s_update_note, sizeof(s_update_note),
                 "This folder holds version %s. Click Generate & rebuild to update to %s; your saves and mods stay.", have, want);
    else
        snprintf(s_update_note, sizeof(s_update_note),
                 "The game in this folder is not version %s yet. Click Generate & rebuild to update; your saves and mods stay.", want);
    fprintf(stderr, "codegen_setup: %s\n", s_update_note);
#if defined(_WIN32)
    _putenv_s(cfg->force_setup_env, "update");
#else
    setenv(cfg->force_setup_env, "update", 1);
#endif
}
#endif

/* 3. The reason in the setup window. */
void psx_game_codegen_setup_apply(RecompLauncherCGameInfo* gi) {
    psxrecomp_codegen_host_apply(gi, &kCodegenConfig);
    if (s_update_note[0]) gi->prepare_disc_note = s_update_note;
}

/* 4. Replace your psx_game_codegen_forward_if_built. */
void psx_game_codegen_forward_if_built(int argc, char** argv) {
#if defined(PSX_HAS_GAME_DISPATCH)
    /* The game the setup has just built and started inherits the variable set above: it must not open the setup again. */
    const char* force = getenv(kCodegenConfig.force_setup_env);
    if (force && strcmp(force, "update") == 0) {
#if defined(_WIN32)
        _putenv_s(kCodegenConfig.force_setup_env, "");
#else
        unsetenv(kCodegenConfig.force_setup_env);
#endif
    }
#else
    force_setup_if_outdated(&kCodegenConfig);
#endif
    psxrecomp_codegen_host_forward_if_built(&kCodegenConfig, argc, argv);
}
