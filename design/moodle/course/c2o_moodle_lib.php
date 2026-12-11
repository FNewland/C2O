<?php
// Shared helpers for the ORBIT NORTH course scripts (build_course.php, notices.php, verify_course.php).
// Each script loads this file, then the Moodle config (c2o_config_path()), at global scope.

/** The Moodle config.php: --config=PATH, else $MOODLE_CONFIG, else the communiversity.studio server path. */
function c2o_config_path(): string {
    foreach ($GLOBALS['argv'] ?? [] as $a) {
        if (strpos($a, '--config=') === 0) {
            return substr($a, 9);
        }
    }
    return getenv('MOODLE_CONFIG') ?: '/var/www/learn.communiversity.studio/config.php';
}

/** Read manifest.json (next to the script unless --manifest or $C2O_MANIFEST says otherwise). */
function c2o_manifest(string $given = ''): array {
    $f = $given ?: (getenv('C2O_MANIFEST') ?: __DIR__ . '/manifest.json');
    if (!is_readable($f)) {
        cli_error("cannot read $f (is the bundle readable by www-data?)");
    }
    $m = json_decode(file_get_contents($f), true);
    if (!is_array($m) || empty($m['sections'])) {
        cli_error("$f is not a course manifest");
    }
    $m['_dir'] = dirname(realpath($f));
    return $m;
}

/** A path from the manifest: bundles list files relative to the manifest. */
function c2o_abs(array $m, string $p): string {
    return ($p !== '' && $p[0] === '/') ? $p : $m['_dir'] . '/' . $p;
}

/** The date condition Moodle stores for "from this time on", shown greyed out with its date before then. */
function c2o_date_tree(int $t): string {
    return json_encode(['op' => '&', 'c' => [['type' => 'date', 'd' => '>=', 't' => $t]], 'showc' => [true]]);
}

/** Every course module of the course with its idnumber and module name. */
function c2o_cms(int $courseid): array {
    global $DB;
    return $DB->get_records_sql(
        "SELECT cm.id, cm.idnumber, cm.instance, cm.section, cm.visible, cm.availability, cm.completion,
                cm.completionview, cm.completiongradeitemnumber, m.name AS modname
           FROM {course_modules} cm
           JOIN {modules} m ON m.id = cm.module
          WHERE cm.course = ? AND cm.deletioninprogress = 0
       ORDER BY cm.id", [$courseid]);
}

/** idnumber => cm (first one; duplicates are reported by the caller). */
function c2o_cms_by_idnumber(array $cms, ?array &$dups = null): array {
    $out = [];
    $dups = [];
    foreach ($cms as $cm) {
        if ((string)$cm->idnumber === '') {
            continue;
        }
        if (isset($out[$cm->idnumber])) {
            $dups[] = $cm->idnumber;
            continue;
        }
        $out[$cm->idnumber] = $cm;
    }
    return $out;
}

/** "Mon 11 Jan 2027 20:45 EST" in Toronto time, for logs. */
function c2o_local(int $t): string {
    $d = new DateTime('@' . $t);
    $d->setTimezone(new DateTimeZone('America/Toronto'));
    return $d->format('D j M Y H:i T');
}

/** Read h5p.json and the video entry of an .h5p file; [lang, videosize, error]. */
function c2o_h5p_info(string $path): array {
    if (!is_file($path) || filesize($path) === 0) {
        return [null, 0, 'empty or missing file'];
    }
    if (!class_exists('ZipArchive')) {
        return [null, 0, 'php-zip is not installed: cannot look inside the package'];
    }
    $z = new ZipArchive();
    if ($z->open($path) !== true) {
        return [null, 0, 'not a readable zip'];
    }
    $hj = json_decode((string)$z->getFromName('h5p.json'), true);
    $cj = json_decode((string)$z->getFromName('content/content.json'), true);
    if (!is_array($hj) || !is_array($cj)) {
        $z->close();
        return [null, 0, 'h5p.json or content/content.json missing or unreadable'];
    }
    $vp = $cj['interactiveVideo']['video']['files'][0]['path'] ?? '';
    $st = $vp ? $z->statName('content/' . $vp) : false;
    $z->close();
    return [$hj['language'] ?? null, $st ? (int)$st['size'] : 0, $st ? '' : "no video file inside (content/$vp)"];
}

/** Back up a course to $path (with user data when $users, for a rollback point). */
function c2o_backup(int $courseid, string $path, bool $users): void {
    global $CFG;
    if (!is_writable(dirname($path)) || (file_exists($path) && !is_writable($path))) {
        cli_error("cannot write the backup to $path (www-data needs write access to " . dirname($path) . "); nothing changed");
    }
    require_once($CFG->dirroot . '/backup/util/includes/backup_includes.php');
    $bc = new backup_controller(backup::TYPE_1COURSE, $courseid, backup::FORMAT_MOODLE,
        backup::INTERACTIVE_NO, backup::MODE_GENERAL, get_admin()->id);
    $plan = $bc->get_plan();
    foreach (['users' => (int)$users, 'anonymize' => 0, 'role_assignments' => (int)$users, 'activities' => 1,
              'blocks' => 1, 'filters' => 1, 'comments' => (int)$users, 'badges' => 0, 'calendarevents' => 1,
              'userscompletion' => (int)$users, 'logs' => 0, 'grade_histories' => 0, 'groups' => 1,
              'competencies' => 0, 'contentbankcontent' => 0, 'legacyfiles' => 0] as $name => $v) {
        if ($plan->setting_exists($name)) {
            $s = $plan->get_setting($name);
            if ($s->get_status() == base_setting::NOT_LOCKED) {
                $s->set_value($v);
            }
        }
    }
    $bc->execute_plan();
    $file = $bc->get_results()['backup_destination'];
    if (!$file->copy_content_to($path) || !filesize($path)) {
        cli_error("the backup could not be written to $path; nothing changed");
    }
    $bc->destroy();
    printf("backup %s (%.0f MB)\n", $path, filesize($path) / 1e6);
}
