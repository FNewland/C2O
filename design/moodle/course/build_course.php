<?php
// Build or update the ORBIT NORTH course from manifest.json.
//
// Idempotent: the course is found by its shortname and every activity by its idnumber, so running
// the script again brings the course in line with the manifest and changes only what differs.
// Students' posts, wiki pages and database entries are never touched.
//
//   sudo -u www-data php8.3 build_course.php [options]
//
//   --config=PATH      Moodle config.php (default $MOODLE_CONFIG, else /var/www/learn.communiversity.studio/config.php)
//   --manifest=PATH    manifest.json (default: next to this script)
//   --category=ID      category for a new course (default 3, the ORBIT NORTH category)
//   --shortname=NAME   course to build or update (default: the manifest's, ORBIT-NORTH-W27)
//   --dry-run          print what would change; change nothing
//   --backup=FILE.mbz  before changing an existing course, back it up with user data (rollback point)
//   --prune            delete pages and H5P activities with an idnumber that the manifest no longer lists
//                      (forums, databases and wikis are only reported: they hold students' work)
//   --format=auto|topics|remuiformat   format of a new course (auto: Edwiser's remuiformat if installed)
//   --backup-new=FILE.mbz  after the build, back the course up without users (a portable copy)
define('CLI_SCRIPT', true);
require_once(__DIR__ . '/c2o_moodle_lib.php');
require(c2o_config_path());
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->libdir . '/filelib.php');
require_once($CFG->libdir . '/gradelib.php');
require_once($CFG->dirroot . '/course/lib.php');
require_once($CFG->dirroot . '/course/modlib.php');

[$opts, $unrec] = cli_get_params(['config' => '', 'manifest' => '', 'category' => 3, 'shortname' => '',
    'dry-run' => false, 'backup' => '', 'prune' => false, 'format' => 'auto', 'backup-new' => '', 'help' => false],
    ['h' => 'help', 'n' => 'dry-run']);
if ($unrec) {
    cli_error('unknown option(s): ' . implode(' ', $unrec));
}
if ($opts['help']) {
    echo preg_replace('/^\/\/ ?/m', '', implode("\n", array_slice(file(__FILE__, FILE_IGNORE_NEW_LINES), 1, 19))) . "\n";
    exit(0);
}
$dry = !empty($opts['dry-run']);
\core\session\manager::set_user(get_admin());
$m = c2o_manifest($opts['manifest']);
$fs = get_file_storage();
$count = ['create' => 0, 'update' => 0, 'same' => 0, 'move' => 0];

$say = function (string $msg) use ($dry) {
    echo ($dry ? '[dry-run] ' : '') . $msg . "\n";
};

// ── site settings the course depends on ────────────────────────────────────────────────────
$stop = [];
if (empty($CFG->enableavailability)) {
    $stop[] = "restrict access is off: dated release needs it. Fix: php8.3 admin/cli/cfg.php --name=enableavailability --set=1";
}
if (empty($CFG->enablecompletion)) {
    $stop[] = "completion tracking is off. Fix: php8.3 admin/cli/cfg.php --name=enablecompletion --set=1";
}
foreach ($stop as $s) {
    echo "STOP: $s\n";
}
if ($stop && !$dry) {
    exit(1);
}

// ── the course ──────────────────────────────────────────────────────────────────────────────
$shortname = $opts['shortname'] ?: $m['course']['shortname'];
$nsec = count($m['sections']);
$course = $DB->get_record('course', ['shortname' => $shortname]);
$format = $opts['format'];
if ($format === 'auto') {
    $format = core_component::get_component_directory('format_remuiformat') ? 'remuiformat' : 'topics';
}
if (!$course) {
    $say("create course $shortname in category {$opts['category']} (format $format, $nsec sections)");
    if (!$DB->record_exists('course_categories', ['id' => (int)$opts['category']])) {
        cli_error("category {$opts['category']} does not exist");
    }
    if ($dry) {
        foreach ($m['sections'] as $sn => $s) {
            foreach ($s['items'] as $it) {
                $say("  [$sn] create {$it['type']} {$it['idnumber']}");
                $count['create']++;
            }
        }
        echo "dry run: {$count['create']} items would be created\n";
        exit(0);
    }
    $c = (object)[
        'fullname' => $m['course']['fullname'], 'shortname' => $shortname, 'category' => (int)$opts['category'],
        'format' => $format, 'numsections' => $nsec - 1, 'summary' => $m['course']['summary'],
        'summaryformat' => FORMAT_HTML, 'showgrades' => 0, 'enablecompletion' => 1, 'showcompletionconditions' => 1,
        'lang' => '', 'newsitems' => 5, 'visible' => 1,
        'startdate' => $m['course']['startdate'] ?? time(), 'enddate' => $m['course']['enddate'] ?? 0,
        // Edwiser card format: card layout (option of format_remuiformat; ignored by other formats)
        'remuicourseformat' => 0,
    ];
    $course = create_course($c);
    echo "course {$course->id} created\n";
} else {
    $say("update course $shortname (id {$course->id}, format {$course->format})");
    if ($opts['backup'] && !$dry) {
        c2o_backup($course->id, $opts['backup'], true);
    }
    $upd = [];
    foreach (['fullname', 'summary', 'startdate', 'enddate'] as $k) {
        if (isset($m['course'][$k]) && (string)$course->$k !== (string)$m['course'][$k]) {
            $upd[$k] = $m['course'][$k];
        }
    }
    foreach (['enablecompletion' => 1, 'showgrades' => 0] as $k => $v) {
        if ((int)$course->$k !== $v) {
            $upd[$k] = $v;
        }
    }
    if ($opts['format'] !== 'auto' && $course->format !== $format) {
        $upd['format'] = $format;
    }
    if ($upd) {
        $say('  course settings: ' . implode(', ', array_keys($upd)));
        if (!$dry) {
            $DB->update_record('course', (object)(['id' => $course->id] + $upd));
            $course = $DB->get_record('course', ['id' => $course->id], '*', MUST_EXIST);
        }
    }
}

// One section per page. With "all sections on one page", Moodle links a section to an anchor on the
// course page, so a card of the Edwiser card format only reloads the page (seen on the live site,
// 12 Dec 2026). Formats without this option are left alone.
if (isset($course->id)) {
    $fmt = course_get_format($course->id);
    $fo = $fmt->get_format_options();
    if (array_key_exists('coursedisplay', $fo) && (int)$fo['coursedisplay'] !== COURSE_DISPLAY_MULTIPAGE) {
        $say('  course layout: one section per page');
        if (!$dry) {
            $fmt->update_course_format_options(['coursedisplay' => COURSE_DISPLAY_MULTIPAGE]);
        }
    }
}
require_once($CFG->dirroot . '/mod/forum/lib.php');
$news = forum_get_course_forum($course->id, 'news');
$newsname = '<span lang="en" class="multilang">Announcements</span><span lang="fr" class="multilang">Annonces</span>';
if ($news && $news->name !== $newsname && !$dry) {
    $DB->set_field('forum', 'name', $newsname, ['id' => $news->id]);
}
if (!$dry) {
    course_create_sections_if_missing($course, range(0, $nsec - 1));
}

// ── activities ──────────────────────────────────────────────────────────────────────────────
$cms = c2o_cms($course->id);
$byid = c2o_cms_by_idnumber($cms, $dups);
foreach (array_unique($dups) as $d) {
    echo "WARNING: idnumber $d is used by more than one activity; only the first is updated\n";
}
$intro = fn($html) => ['text' => $html, 'format' => FORMAT_HTML, 'itemid' => file_get_unused_draft_itemid()];
$draft = function (string $path, string $name) use ($fs) {
    global $USER;
    $itemid = file_get_unused_draft_itemid();
    $fs->create_file_from_pathname(['contextid' => context_user::instance($USER->id)->id, 'component' => 'user',
        'filearea' => 'draft', 'itemid' => $itemid, 'filepath' => '/', 'filename' => $name], $path);
    return $itemid;
};
// Replace the files of an area when they differ from the manifest's (by name and content hash).
$syncfiles = function (int $ctxid, string $component, string $area, array $files, bool $ownerless) use ($fs, $m, $dry, $say) {
    $want = [];
    foreach ($files as $f) {
        $path = c2o_abs($m, $f['path']);
        if (!is_readable($path)) {
            cli_error("cannot read $path");
        }
        $want[$f['name']] = sha1_file($path);
    }
    $have = [];
    foreach ($fs->get_area_files($ctxid, $component, $area, 0, 'filename', false) as $sf) {
        $have[$sf->get_filename()] = $sf->get_contenthash();
    }
    ksort($want);
    ksort($have);
    if ($want === $have) {
        return false;
    }
    $say("    files $component/$area: " . implode(', ', array_keys($want)));
    if ($dry) {
        return true;
    }
    $fs->delete_area_files($ctxid, $component, $area, 0);
    foreach ($files as $f) {
        $rec = ['contextid' => $ctxid, 'component' => $component, 'filearea' => $area, 'itemid' => 0,
                'filepath' => '/', 'filename' => $f['name']];
        if ($ownerless) {
            $rec['userid'] = null;      // an ownerless .h5p is system-trusted, so its libraries can deploy
        }
        $fs->create_file_from_pathname($rec, c2o_abs($m, $f['path']));
    }
    return true;
};

$placement = [];     // section number => [cmid, ...] in manifest order
$cmids = [];         // idnumber => [cmid, modname]
$avail = [];         // cmid => wanted availability (JSON or null)
$pages = [];         // page instance id => content with @@CM links
foreach ($m['sections'] as $sn => $s) {
    foreach ($s['items'] as $it) {
        $idn = $it['idnumber'];
        $type = $it['type'];
        if (!in_array($type, ['page', 'h5pactivity', 'data', 'forum', 'wiki'], true)) {
            cli_error("$idn: type $type is not allowed on this site (no graded or submitted work)");
        }
        $cm = $byid[$idn] ?? null;
        if ($cm && $cm->modname !== $type) {
            cli_error("$idn exists as a {$cm->modname}, the manifest wants a $type: rename or delete it first");
        }
        $base = ['course' => $course->id, 'section' => $sn, 'visible' => 1, 'name' => $it['name'], 'cmidnumber' => $idn];
        if (!$cm) {
            $say("  [$sn] create $type $idn");
            $count['create']++;
            if ($dry) {
                continue;
            }
            switch ($type) {
                case 'page':
                    $mi = (object)($base + ['modulename' => 'page', 'introeditor' => $intro(''),
                        'content' => $it['content'], 'contentformat' => FORMAT_HTML,
                        'display' => 5, 'printintro' => 0, 'printlastmodified' => 0]);
                    $new = create_module($mi);
                    $syncfiles(context_module::instance($new->coursemodule)->id, 'mod_page', 'content', $it['files'], true);
                    break;
                case 'h5pactivity':
                    // Tracked attempts (anonymous statistics), no grade item; complete once opened.
                    $mi = (object)($base + ['modulename' => 'h5pactivity', 'introeditor' => $intro($it['intro']),
                        'packagefile' => $draft(c2o_abs($m, $it['file']['path']), $it['file']['name']),
                        'enabletracking' => 1, 'grademethod' => 1, 'reviewmode' => 1, 'grade' => 0,
                        'displayoptions' => 0, 'showdescription' => 0,
                        'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 1, 'completionusegrade' => 0]);
                    $new = create_module($mi);
                    break;
                case 'data':
                    require_once($CFG->dirroot . '/mod/data/lib.php');
                    $mi = (object)($base + ['modulename' => 'data', 'introeditor' => $intro($it['intro']),
                        'approval' => 0, 'manageapproved' => 1, 'comments' => 1, 'requiredentries' => 0,
                        'requiredentriestoview' => 0, 'maxentries' => 0, 'rssarticles' => 0, 'assessed' => 0,
                        'scale' => 0, 'timeavailablefrom' => 0, 'timeavailableto' => 0, 'timeviewfrom' => 0,
                        'timeviewto' => 0]);
                    $new = create_module($mi);
                    $data = $DB->get_record('data', ['id' => $new->instance], '*', MUST_EXIST);
                    foreach ($it['fields'] as $fd) {
                        $field = data_get_field_new($fd['type'], $data);
                        $rec = (object)['name' => $fd['name'], 'description' => $fd['description'],
                                        'required' => empty($fd['required']) ? 0 : 1];
                        if (!empty($fd['options'])) {
                            $rec->param1 = implode("\n", $fd['options']);
                        }
                        if ($fd['type'] === 'file') {
                            $rec->param3 = 50 * 1024 * 1024;
                        }
                        if ($fd['type'] === 'textarea') {
                            $rec->param2 = 60;
                            $rec->param3 = 8;
                        }
                        $field->define_field($rec);
                        $field->insert_field();
                    }
                    break;
                case 'forum':
                    $mi = (object)($base + ['modulename' => 'forum', 'type' => 'general', 'introeditor' => $intro($it['intro']),
                        'assessed' => 0, 'scale' => 0, 'grade_forum' => 0, 'forcesubscribe' => 0, 'trackingtype' => 1,
                        'maxbytes' => 0, 'maxattachments' => 9]);
                    $new = create_module($mi);
                    break;
                case 'wiki':
                    $mi = (object)($base + ['modulename' => 'wiki', 'introeditor' => $intro($it['intro']),
                        'wikimode' => 'collaborative', 'firstpagetitle' => $it['firstpage'], 'defaultformat' => 'html',
                        'forceformat' => 0, 'editbegin' => 0, 'editend' => 0]);
                    $new = create_module($mi);
                    break;
            }
            $cm = (object)['id' => $new->coursemodule, 'instance' => $new->instance, 'modname' => $type,
                           'availability' => null, 'section' => 0];
        } else {
            // Update in place: name, text, files, settings. Students' content is never touched.
            $inst = $DB->get_record($type, ['id' => $cm->instance], '*', MUST_EXIST);
            $ctxid = context_module::instance($cm->id)->id;
            $changed = [];
            if ($inst->name !== $it['name']) {
                $changed['name'] = $it['name'];
            }
            if (isset($it['intro']) && (string)$inst->intro !== (string)$it['intro']) {
                $changed['intro'] = $it['intro'];
                $changed['introformat'] = FORMAT_HTML;
            }
            $files = false;
            if ($type === 'page') {
                $files = $syncfiles($ctxid, 'mod_page', 'content', $it['files'], true);
            } else if ($type === 'h5pactivity') {
                $files = $syncfiles($ctxid, 'mod_h5pactivity', 'package', [$it['file']], false);
                foreach (['grade' => 0, 'enabletracking' => 1] as $k => $v) {
                    if ((int)$inst->$k !== $v) {
                        $changed[$k] = $v;
                    }
                }
                if ((int)$cm->completion !== COMPLETION_TRACKING_AUTOMATIC || (int)$cm->completionview !== 1
                        || $cm->completiongradeitemnumber !== null) {
                    $say("    $idn: completion = opened");
                    if (!$dry) {
                        $DB->update_record('course_modules', (object)['id' => $cm->id,
                            'completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 1,
                            'completiongradeitemnumber' => null, 'completionpassgrade' => 0]);
                    }
                }
            }
            if ($changed || $files) {
                $say("  [$sn] update $type $idn" . ($changed ? ' (' . implode(', ', array_keys($changed)) . ')' : ''));
                $count['update']++;
                if (!$dry && $changed) {
                    $DB->update_record($type, (object)(['id' => $cm->instance, 'timemodified' => time()] + $changed));
                }
                if (!$dry && $type === 'page' && $files) {
                    $DB->set_field('page', 'revision', $inst->revision + 1, ['id' => $cm->instance]);
                }
                if (!$dry && $type === 'h5pactivity' && isset($changed['grade'])) {
                    // the old practice-score grade item goes; the site keeps no grades
                    grade_update('mod/h5pactivity', $course->id, 'mod', 'h5pactivity', $cm->instance, 0, null, ['deleted' => 1]);
                }
            } else {
                $count['same']++;
            }
        }
        $cmids[$idn] = [(int)$cm->id, $type];
        $placement[$sn][] = (int)$cm->id;
        if ($type === 'page') {
            $pages[(int)$cm->instance] = $it['content'];
        }
        // Wanted availability: a dated release, or (intensive layout) the old "previous video" chain.
        $want = null;
        if (!empty($it['available_from'])) {
            $want = c2o_date_tree((int)$it['available_from']);
        }
        if (!empty($it['after_any'])) {
            $want = ['after_any' => $it['after_any']];
        }
        $avail[(int)$cm->id] = [$want, $cm->availability, $idn];
    }
}

// Links between items: @@CM:<idnumber>@@ -> that item's page.
$resolve = function (string $html) use ($cmids, $dry) {
    return preg_replace_callback('/@@CM:([A-Za-z0-9_-]+)@@/', function ($mm) use ($cmids, $dry) {
        if (!isset($cmids[$mm[1]])) {
            if ($dry) {
                return '#new-' . $mm[1];
            }
            echo "WARNING: link to {$mm[1]}, which is not in the course (left as #)\n";
            return '#';
        }
        [$cmid, $mod] = $cmids[$mm[1]];
        return (new moodle_url("/mod/$mod/view.php", ['id' => $cmid]))->out(false);
    }, $html);
};
foreach ($pages as $pid => $content) {
    $want = $resolve($content);
    $have = $DB->get_field('page', 'content', ['id' => $pid]);
    if ($have !== $want) {
        $say("  page $pid: content");
        if (!$dry) {
            $DB->update_record('page', (object)['id' => $pid, 'content' => $want, 'contentformat' => FORMAT_HTML,
                'timemodified' => time(), 'revision' => $DB->get_field('page', 'revision', ['id' => $pid]) + 1]);
        }
    }
}

// Availability of activities.
foreach ($avail as $cmid => [$want, $have, $idn]) {
    if (is_array($want)) {           // the intensive's unlock chain, built from completion of the previous pair
        $conds = [];
        foreach ($want['after_any'] as $id) {
            if (isset($cmids[$id])) {
                $conds[] = ['type' => 'completion', 'cm' => $cmids[$id][0], 'e' => COMPLETION_COMPLETE];
            }
        }
        $want = $conds ? json_encode(['op' => '|', 'show' => true, 'c' => $conds]) : null;
    }
    if ((string)$have !== (string)$want) {
        $say("  $idn: access " . ($want ? (str_contains($want, '"date"') ? 'from ' . c2o_local(json_decode($want, true)['c'][0]['t']) : 'after the previous video') : 'open'));
        if (!$dry) {
            $DB->set_field('course_modules', 'availability', $want, ['id' => $cmid]);
        }
    }
}

// ── sections: names, summaries, dated release, and the order of activities ─────────────────
$secs = [];
foreach ($DB->get_records('course_sections', ['course' => $course->id], 'section') as $r) {
    $secs[(int)$r->section] = $r;
}
$inmanifest = [];
foreach ($placement as $ids) {
    foreach ($ids as $id) {
        $inmanifest[$id] = true;
    }
}
foreach ($secs as $sn => $rec) {
    $s = $m['sections'][$sn] ?? null;
    $upd = [];
    if ($s) {
        if ($s['name'] !== null && (string)$rec->name !== (string)$s['name']) {
            $upd['name'] = $s['name'];
        }
        $summary = $resolve((string)$s['summary']);
        if ((string)$rec->summary !== $summary) {
            $upd['summary'] = $summary;
            $upd['summaryformat'] = FORMAT_HTML;
        }
        $want = !empty($s['available_from']) ? c2o_date_tree((int)$s['available_from']) : null;
        if ((string)$rec->availability !== (string)$want) {
            $upd['availability'] = $want;
            $say("  section $sn: " . ($want ? 'opens ' . c2o_local((int)$s['available_from']) : 'always open'));
        }
    } else if ($sn >= $nsec) {
        echo "NOTE: section $sn is not in the manifest (left as it is)\n";
    }
    // order: the manifest's activities, then anything else already in the section
    $leftover = array_values(array_filter(explode(',', (string)$rec->sequence),
        fn($id) => $id !== '' && !isset($inmanifest[(int)$id])));
    $seq = implode(',', array_merge($placement[$sn] ?? [], $leftover));
    if ($seq !== (string)$rec->sequence) {
        $upd['sequence'] = $seq;
        $count['move']++;
    }
    if ($upd) {
        if (array_diff(array_keys($upd), ['sequence', 'availability'])) {
            $say("  section $sn: " . implode(', ', array_diff(array_keys($upd), ['sequence', 'availability'])));
        }
        if (!$dry) {
            $DB->update_record('course_sections', (object)(['id' => $rec->id, 'timemodified' => time()] + $upd));
            foreach ($placement[$sn] ?? [] as $cmid) {
                $DB->set_field('course_modules', 'section', $rec->id, ['id' => $cmid]);
            }
        }
    }
}

// ── activities this script made earlier that the manifest no longer lists ───────────────────
foreach (c2o_cms($course->id) as $cm) {
    if ((string)$cm->idnumber === '' || isset($cmids[$cm->idnumber])) {
        continue;
    }
    if (in_array($cm->modname, ['page', 'h5pactivity'], true)) {
        if ($opts['prune']) {
            $say("  delete {$cm->modname} {$cm->idnumber} (no longer in the manifest)");
            if (!$dry) {
                course_delete_module($cm->id);
            }
        } else {
            echo "ORPHAN: {$cm->modname} {$cm->idnumber} is not in the manifest (--prune deletes it)\n";
        }
    } else {
        echo "ORPHAN: {$cm->modname} {$cm->idnumber} is not in the manifest (kept: it may hold students' work)\n";
    }
}

// No grades on this site: remove any grade item left on an H5P activity.
foreach (grade_item::fetch_all(['courseid' => $course->id, 'itemtype' => 'mod', 'itemmodule' => 'h5pactivity']) ?: [] as $gi) {
    $say("  remove grade item of h5pactivity {$gi->iteminstance}");
    if (!$dry) {
        $DB->set_field('h5pactivity', 'grade', 0, ['id' => $gi->iteminstance]);
        $gi->delete('c2o');
    }
}

if (!$dry) {
    rebuild_course_cache($course->id, true);
}
$miss = count($m['missing'] ?? []);
printf("%scourse %s (id %d): %d created, %d updated, %d unchanged, %d sections reordered%s\n", $dry ? 'dry run: ' : '',
    $shortname, $course->id, $count['create'], $count['update'], $count['same'], $count['move'],
    $miss ? "; the manifest left out $miss missing items (see verify_course.php)" : '');

if ($opts['backup-new'] && !$dry) {
    c2o_backup($course->id, $opts['backup-new'], false);
}
