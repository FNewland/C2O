<?php
// The after-class notices: one Announcements post per week, in English and French, created in
// advance with a display start ("timed post") at the notice time, so Moodle shows it and e-mails it
// to every enrolled student at the first cron run after that time.
//
//   sudo -u www-data php8.3 notices.php [--list]                 what is scheduled, sent, held or edited
//   sudo -u www-data php8.3 notices.php --sync --author=USERNAME create missing posts; update posts whose
//                                                                source changed, if nobody edited them in Moodle
//   sudo -u www-data php8.3 notices.php --hold=week05             keep a notice back (it stays a hidden draft)
//   sudo -u www-data php8.3 notices.php --release=week05          put it back on its scheduled time
//
//   --config=PATH --manifest=PATH --shortname=NAME   as for build_course.php
//   --dry-run          print what would change
//   --allow-standin    also post notices the manifest made from schedule.yaml because WP1's text was missing
//   --force            with --sync, overwrite a future post even if it was edited in Moodle
//
// Once a notice is posted, the place to edit it is the post itself in the Announcements forum
// (teachers see it there before its time). --sync never overwrites an edited post and never
// touches a post whose time has come. Posts are recognised by a hidden marker at the end of the
// message (an HTML comment) or, failing that, by their subject.
define('CLI_SCRIPT', true);
require_once(__DIR__ . '/c2o_moodle_lib.php');
require(c2o_config_path());
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->dirroot . '/mod/forum/lib.php');

[$opts, $unrec] = cli_get_params(['config' => '', 'manifest' => '', 'shortname' => '', 'list' => false, 'sync' => false,
    'hold' => '', 'release' => '', 'author' => '', 'dry-run' => false, 'allow-standin' => false, 'force' => false,
    'help' => false], ['h' => 'help', 'n' => 'dry-run']);
if ($unrec) {
    cli_error('unknown option(s): ' . implode(' ', $unrec));
}
if ($opts['help']) {
    echo preg_replace('/^\/\/ ?/m', '', implode("\n", array_slice(file(__FILE__, FILE_IGNORE_NEW_LINES), 1, 21))) . "\n";
    exit(0);
}
const C2O_HOLD = 4102444800;      // 1 January 2100: a held notice is never shown
$dry = !empty($opts['dry-run']);
\core\session\manager::set_user(get_admin());
$m = c2o_manifest($opts['manifest']);
$shortname = $opts['shortname'] ?: $m['course']['shortname'];
$course = $DB->get_record('course', ['shortname' => $shortname]);
if (!$course) {
    cli_error("course $shortname not found: run build_course.php first");
}
$forum = forum_get_course_forum($course->id, 'news');
$cm = get_coursemodule_from_instance('forum', $forum->id, $course->id, false, MUST_EXIST);
$now = time();
$changing = $opts['sync'] || $opts['hold'] || $opts['release'];

if (empty($CFG->forum_enabletimedposts)) {
    echo "Timed posts are OFF on this site. A notice posted now would be shown and e-mailed at once.\n"
       . "Turn them on first: sudo -u www-data php8.3 admin/cli/cfg.php --name=forum_enabletimedposts --set=1\n";
    if ($changing) {
        exit(1);
    }
}
if ((int)$forum->forcesubscribe !== FORUM_FORCESUBSCRIBE) {
    echo "NOTE: the Announcements forum is not set to forced subscription; students who unsubscribed get no e-mail.\n";
}

$marker = fn(string $key, string $sha) => "\n<!-- c2o-notice:$key sha1=$sha -->";
$strip = fn(string $msg) => preg_replace('/\n?<!-- c2o-notice:[\w-]+ sha1=[0-9a-f]+ -->\s*$/', '', $msg);

// Existing posts in the Announcements forum, by marker key or subject.
$posts = $DB->get_records_sql(
    "SELECT d.id AS discussion, d.name, d.timestart, d.timeend, p.id AS post, p.message, p.mailed, p.created
       FROM {forum_discussions} d JOIN {forum_posts} p ON p.id = d.firstpost
      WHERE d.forum = ?", [$forum->id]);
$found = [];
foreach ($posts as $p) {
    if (preg_match('/<!-- c2o-notice:([\w-]+) sha1=([0-9a-f]+) -->\s*$/', $p->message, $mm)) {
        $p->key = $mm[1];
        $p->marksha = $mm[2];
        $found[$mm[1]] = $p;
    }
}
foreach ($m['notices'] as $n) {
    if (!isset($found[$n['key']])) {
        foreach ($posts as $p) {
            if ($p->name === $n['subject']) {
                $p->key = $n['key'];
                $p->marksha = null;
                $found[$n['key']] = $p;
            }
        }
    }
}

$author = null;
if ($opts['sync']) {
    $author = $opts['author'] ? $DB->get_record('user', ['username' => $opts['author'], 'deleted' => 0]) : get_admin();
    if (!$author) {
        cli_error("no user {$opts['author']}");
    }
    $ctx = context_course::instance($course->id);
    if (!is_siteadmin($author) && !has_capability('mod/forum:addnews', context_module::instance($cm->id), $author)) {
        cli_error("{$author->username} cannot post announcements in this course");
    }
}

$rows = [];
foreach ($m['notices'] as $n) {
    $key = $n['key'];
    $p = $found[$key] ?? null;
    $at = (int)$n['send_at'];
    $state = '';
    if (!$p) {
        $state = 'missing';
        if ($opts['sync']) {
            if ($at <= $now) {
                $state = 'missing (its time has passed: not posted; post it by hand if still wanted)';
            } else if (!empty($n['standin']) && !$opts['allow-standin']) {
                $state = 'missing (only a stand-in text exists: write the notice, or use --allow-standin)';
            } else {
                $state = 'created';
                if (!$dry) {
                    $d = (object)['course' => $course->id, 'forum' => $forum->id, 'name' => $n['subject'],
                        'message' => $n['message'] . $marker($key, $n['sha1']), 'messageformat' => FORMAT_HTML,
                        'messagetrust' => 0, 'mailnow' => 0, 'groupid' => -1, 'timestart' => $at, 'timeend' => 0,
                        'pinned' => FORUM_DISCUSSION_UNPINNED, 'timelocked' => 0, 'attachments' => null];
                    $did = forum_add_discussion($d, null, null, $author->id);
                    // listed among the announcements at its release time, not at the day it was prepared
                    $DB->set_field('forum_discussions', 'timemodified', $at, ['id' => $did]);
                }
            }
        }
    } else {
        $edited = $p->marksha === null || sha1($strip($p->message)) !== $p->marksha;
        $held = (int)$p->timestart >= C2O_HOLD;
        if ($p->mailed || ((int)$p->timestart > 0 && (int)$p->timestart <= $now) || ((int)$p->timestart === 0 && !$held)) {
            $state = $p->mailed ? 'sent' : 'visible (time passed; e-mail pending at the next cron run)';
        } else if ($opts['hold'] === $key) {
            $state = 'held';
            if (!$dry) {
                $DB->set_field('forum_discussions', 'timestart', C2O_HOLD, ['id' => $p->discussion]);
            }
        } else if ($opts['release'] === $key) {
            $state = "released for " . c2o_local($at);
            if (!$dry) {
                $DB->set_field('forum_discussions', 'timestart', $at, ['id' => $p->discussion]);
                $DB->set_field('forum_discussions', 'timemodified', $at, ['id' => $p->discussion]);
            }
        } else if ($held) {
            $state = 'HELD (will not go out; --release=' . $key . ' to restore)';
        } else {
            $state = ((int)$p->timestart === $at) ? 'scheduled' : 'scheduled at a time changed in Moodle: ' . c2o_local((int)$p->timestart);
            if ($edited) {
                $state .= ', edited in Moodle (kept)';
            }
            if ($opts['sync'] && $p->marksha !== $n['sha1'] && (!$edited || $opts['force'])) {
                $state .= ', text updated from the source';
                if (!$dry) {
                    $DB->update_record('forum_posts', (object)['id' => $p->post, 'subject' => $n['subject'],
                        'message' => $n['message'] . $marker($key, $n['sha1']), 'messageformat' => FORMAT_HTML,
                        'modified' => time()]);
                    $DB->set_field('forum_discussions', 'name', $n['subject'], ['id' => $p->discussion]);
                }
            }
        }
    }
    $rows[] = sprintf("%-7s %-26s %s%s", $key, c2o_local($at), $state, !empty($n['standin']) ? '  [stand-in text]' : '');
}
echo ($dry ? "[dry-run] " : '') . "Announcements of $shortname (forum {$forum->id}); now " . c2o_local($now) . "\n";
echo implode("\n", $rows) . "\n";
$extra = array_diff(array_keys($found), array_column($m['notices'], 'key'));
foreach ($extra as $k) {
    echo "NOTE: a post marked $k is not in the manifest (left alone)\n";
}
