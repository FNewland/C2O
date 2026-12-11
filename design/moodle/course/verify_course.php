<?php
// Check the ORBIT NORTH course on the server against manifest.json. Changes nothing.
//
//   sudo -u www-data php8.3 verify_course.php [--config=PATH] [--manifest=PATH] [--shortname=NAME]
//
// Exit code 0 when every check passes, 1 otherwise. Checks:
//   site      restrict access, completion, timed posts, multilang filter on content and headings,
//             French language pack, cron and the forum mail task recently run, upload limit
//   course    exists; sections, names and dated release as in the manifest
//   items     every manifest item present (by idnumber), in its section, with its release date
//   videos    every video has an EN and an FR activity; each package is a non-empty H5P file whose
//             h5p.json names the right language, carries its video, and matches the manifest's sha1
//   grades    no graded or submission activity types; no grade items at all
//   notices   one Announcements post per week, at its time, not yet e-mailed if still to come
define('CLI_SCRIPT', true);
require_once(__DIR__ . '/c2o_moodle_lib.php');
require(c2o_config_path());
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->libdir . '/filelib.php');
require_once($CFG->libdir . '/gradelib.php');
require_once($CFG->dirroot . '/mod/forum/lib.php');

[$opts, $unrec] = cli_get_params(['config' => '', 'manifest' => '', 'shortname' => '', 'help' => false], ['h' => 'help']);
if ($unrec) {
    cli_error('unknown option(s): ' . implode(' ', $unrec));
}
if ($opts['help']) {
    echo preg_replace('/^\/\/ ?/m', '', implode("\n", array_slice(file(__FILE__, FILE_IGNORE_NEW_LINES), 1, 13))) . "\n";
    exit(0);
}
$m = c2o_manifest($opts['manifest']);
$fs = get_file_storage();
$fail = 0;
$warn = 0;
$ok = function (bool $cond, string $what, bool $soft = false) use (&$fail, &$warn) {
    if ($cond) {
        echo "  ok    $what\n";
    } else if ($soft) {
        echo "  WARN  $what\n";
        $warn++;
    } else {
        echo "  FAIL  $what\n";
        $fail++;
    }
    return $cond;
};

echo "site\n";
$ok(!empty($CFG->enableavailability), 'restrict access is on (dated release)');
$ok(!empty($CFG->enablecompletion), 'completion tracking is on');
$ok(!empty($CFG->forum_enabletimedposts), 'timed forum posts are on (notices wait for their time)');
$states = filter_get_global_states();
$ok(isset($states['multilang']) && (int)$states['multilang']->active === TEXTFILTER_ON, 'multilang filter is on');
$ok(!empty($CFG->filterall), 'filters apply to content and headings (bilingual names)');
$ok(get_string_manager()->translation_exists('fr'), 'French language pack installed');
$lastcron = (int)get_config('tool_task', 'lastcronstart');
$ok($lastcron > time() - 600, 'cron ran in the last 10 minutes (' . ($lastcron ? c2o_local($lastcron) : 'never') . ')');
$task = \core\task\manager::get_scheduled_task('\mod_forum\task\cron_task');
if ($task) {
    $ok(!$task->get_disabled(), 'forum mail task enabled (schedule ' . $task->get_minute() . ' ' . $task->get_hour()
        . ' * * *; last run ' . ($task->get_last_run_time() ? c2o_local($task->get_last_run_time()) : 'never') . ')');
}
$ok(!empty($CFG->noreplyaddress), 'no-reply address set (needed to send forum e-mail)', true);
$tz = core_date::get_server_timezone();
$ok($tz === 'America/Toronto', "server time zone is America/Toronto ($tz): release times show in Ottawa time", true);

$shortname = $opts['shortname'] ?: $m['course']['shortname'];
$course = $DB->get_record('course', ['shortname' => $shortname]);
echo "course $shortname\n";
if (!$ok((bool)$course, 'course exists')) {
    exit(1);
}
echo "  info  id {$course->id}, category {$course->category}, format {$course->format}, visible {$course->visible}\n";
$ok((int)$course->enablecompletion === 1, 'completion on in the course');

// ── sections ────────────────────────────────────────────────────────────────────────────────
$secs = [];
foreach ($DB->get_records('course_sections', ['course' => $course->id], 'section') as $r) {
    $secs[(int)$r->section] = $r;
}
echo "sections\n";
foreach ($m['sections'] as $sn => $s) {
    $rec = $secs[$sn] ?? null;
    if (!$ok((bool)$rec, "section $sn exists")) {
        continue;
    }
    if ($s['name'] !== null) {
        $ok((string)$rec->name === (string)$s['name'], "section $sn name");
    }
    $want = !empty($s['available_from']) ? c2o_date_tree((int)$s['available_from']) : null;
    $ok((string)$rec->availability === (string)$want,
        "section $sn " . ($want ? 'opens ' . c2o_local((int)$s['available_from']) : 'always open'));
}

// ── items ───────────────────────────────────────────────────────────────────────────────────
echo "items\n";
$cms = c2o_cms($course->id);
$byid = c2o_cms_by_idnumber($cms, $dups);
$ok(!$dups, 'idnumbers unique' . ($dups ? ': ' . implode(', ', array_unique($dups)) : ''));
$secid = [];
foreach ($secs as $sn => $r) {
    $secid[(int)$r->id] = $sn;
}
$n = 0;
foreach ($m['sections'] as $sn => $s) {
    foreach ($s['items'] as $it) {
        $n++;
        $cm = $byid[$it['idnumber']] ?? null;
        $msg = "{$it['type']} {$it['idnumber']}";
        if (!$cm) {
            $ok(false, "$msg missing");
            continue;
        }
        $good = $cm->modname === $it['type'] && ($secid[(int)$cm->section] ?? -1) === $sn;
        $want = !empty($it['available_from']) ? c2o_date_tree((int)$it['available_from']) : null;
        if ($want !== null || empty($it['after_any'])) {
            $good = $good && (string)$cm->availability === (string)$want;
        }
        if (!$good) {
            $ok(false, "$msg: type, section or release date differs from the manifest");
        }
    }
}
$ok(true, "$n manifest items checked");
foreach ($m['missing'] ?? [] as $x) {
    $ok(false, "left out of the manifest: $x", true);
}

// ── videos: both languages, right packages ──────────────────────────────────────────────────
echo "videos\n";
$pairs = [];
foreach ($m['sections'] as $s) {
    foreach ($s['items'] as $it) {
        if ($it['type'] === 'h5pactivity') {
            $pairs[$it['video']][$it['lang']] = $it;
        }
    }
}
foreach ($m['videos'] ?? [] as $vid) {
    $pairs[$vid] = $pairs[$vid] ?? [];
}
ksort($pairs);
$h5pok = 0;
foreach ($pairs as $vid => $langs) {
    foreach (['en', 'fr'] as $lang) {
        $idn = $vid . '-' . strtoupper($lang);
        $cm = $byid[$idn] ?? null;
        if (!$cm) {
            $ok(false, "$idn: no activity" . (isset($langs[$lang]) ? '' : ' (and none in the manifest: the package was not built)'));
            continue;
        }
        $files = $fs->get_area_files(context_module::instance($cm->id)->id, 'mod_h5pactivity', 'package', 0, 'id', false);
        $f = reset($files);
        if (!$f || $f->get_filesize() === 0) {
            $ok(false, "$idn: package empty or missing");
            continue;
        }
        $tmp = $f->copy_content_to_temp();
        [$plang, $vsize, $err] = c2o_h5p_info($tmp);
        @unlink($tmp);
        $problems = [];
        if ($err) {
            $problems[] = $err;
        }
        if ($plang !== $lang) {
            $problems[] = "h5p.json language is " . var_export($plang, true);
        }
        if (isset($langs[$lang]['package']['sha1']) && $f->get_contenthash() !== $langs[$lang]['package']['sha1']) {
            $problems[] = 'not the package in the manifest (run build_course.php)';
        }
        $h5p = $DB->get_record('h5p', ['pathnamehash' => $f->get_pathnamehash()]);
        $deployed = $h5p ? ($h5p->contenthash === $f->get_contenthash() ? 'deployed' : 'deployed from an older package')
                         : 'not opened yet';
        if ($problems) {
            $ok(false, "$idn: " . implode('; ', $problems));
        } else {
            $h5pok++;
            if ($h5p && $h5p->contenthash !== $f->get_contenthash()) {
                $ok(false, "$idn: $deployed (it redeploys at the next view)", true);
            }
        }
    }
}
$ok($h5pok === 2 * count($pairs), "$h5pok of " . (2 * count($pairs)) . " video activities are good packages in the right language");

// ── nothing graded, nothing submitted ───────────────────────────────────────────────────────
echo "grades\n";
$graded = ['assign', 'quiz', 'workshop', 'lesson', 'scorm', 'lti', 'choice', 'feedback', 'survey', 'glossary', 'qbank'];
$bad = array_filter($cms, fn($c) => in_array($c->modname, $graded, true));
$ok(!$bad, 'no graded or submission activity types' . ($bad ? ': ' . implode(', ', array_map(fn($c) => "{$c->modname} {$c->id}", $bad)) : ''));
$gi = $DB->count_records_select('grade_items', "courseid = ? AND itemtype = 'mod'", [$course->id]);
$ok($gi === 0, "no activity grade items ($gi)");
$h = $DB->count_records_select('h5pactivity', 'course = ? AND grade <> 0', [$course->id]);
$ok($h === 0, "no H5P activity carries a grade ($h)");
foreach (['data' => 'assessed', 'forum' => 'assessed'] as $mod => $col) {
    $c = $DB->count_records_select($mod, "course = ? AND $col <> 0", [$course->id]);
    $ok($c === 0, "no rated $mod ($c)");
}

// ── notices ─────────────────────────────────────────────────────────────────────────────────
echo "notices\n";
$forum = forum_get_course_forum($course->id, 'news');
$ok((int)$forum->forcesubscribe === FORUM_FORCESUBSCRIBE, 'Announcements: everyone subscribed (forced)');
$posts = $DB->get_records_sql("SELECT d.id, d.name, d.timestart, p.message, p.mailed
                                 FROM {forum_discussions} d JOIN {forum_posts} p ON p.id = d.firstpost
                                WHERE d.forum = ?", [$forum->id]);
foreach ($m['notices'] ?? [] as $nt) {
    $p = null;
    foreach ($posts as $x) {
        if (strpos($x->message, "<!-- c2o-notice:{$nt['key']} ") !== false || $x->name === $nt['subject']) {
            $p = $x;
        }
    }
    $at = (int)$nt['send_at'];
    if (!$p) {
        $ok(false, "{$nt['key']} (" . c2o_local($at) . '): not posted (notices.php --sync)', $at > time());
        continue;
    }
    if ((int)$p->timestart >= 4102444800) {
        $ok(false, "{$nt['key']}: HELD (notices.php --release={$nt['key']})", true);
    } else if ($at > time()) {
        $ok((int)$p->timestart === $at && !$p->mailed, "{$nt['key']}: scheduled for " . c2o_local((int)$p->timestart)
            . ((int)$p->timestart !== $at ? ' (manifest says ' . c2o_local($at) . ')' : ''), (int)$p->timestart !== $at);
    } else {
        $ok(true, "{$nt['key']}: " . ($p->mailed ? 'sent' : 'visible, e-mail pending'));
    }
    if (!empty($nt['standin'])) {
        $ok(false, "{$nt['key']}: the manifest has only a stand-in text for this notice", true);
    }
}

echo $fail ? "\n$fail check(s) failed, $warn warning(s)\n" : "\nall checks passed ($warn warning(s))\n";
exit($fail ? 1 : 0);
