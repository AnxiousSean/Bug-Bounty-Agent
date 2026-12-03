<?php
// Usage: php api_access_map.php <matomo_root>
// Parses (does not execute) plugins/*/API.php and reports, per public method,
// the access-check calls found in its body.
$root = rtrim($argv[1], '/');
$checkRe = '/^(check\w*Access|checkUser\w*|checkUserHasCapability|checkUserIsNotAnonymous|checkAccess\w*|checkSitesAccess|checkIsSuperUser|checkUserHas\w+|isUserHas\w+|hasUserSuperUserAccess|isUserIsAnonymous|checkPermission\w*|validateAccess\w*|build|factory|processRequest|checkSitePermission|checkTokenInUrl|renderReport|renderTemplate\w*|fetch\w*Report|getLastUnitGraph\w*|getGraphParamsModified|checkUser\w*|checkPermission|checkAccess|checkIsEnabled\w*|checkNonce|checkForceSslLoginDisabled)$/';
foreach (glob($argv[2] ?? "$root/plugins/*/API.php") as $file) {
    $plugin = basename(dirname($file));
    $tokens = token_get_all(file_get_contents($file));
    $n = count($tokens);
    for ($i = 0; $i < $n; $i++) {
        if (!is_array($tokens[$i]) || $tokens[$i][0] !== T_FUNCTION) continue;
        // look back for modifiers
        $mods = [];
        for ($j = $i - 1; $j >= 0; $j--) {
            $t = $tokens[$j];
            if (is_array($t) && in_array($t[0], [T_WHITESPACE, T_DOC_COMMENT, T_COMMENT])) continue;
            if (is_array($t) && in_array($t[0], [T_PUBLIC, T_PRIVATE, T_PROTECTED, T_STATIC, T_FINAL, T_ABSTRACT])) { $mods[] = strtolower($t[1]); continue; }
            break;
        }
        // doc comment
        $doc = '';
        for ($j = $i - 1; $j >= 0; $j--) { $t=$tokens[$j]; if (is_array($t) && $t[0]===T_DOC_COMMENT){$doc=$t[1];break;} if (is_array($t) && in_array($t[0],[T_WHITESPACE,T_PUBLIC,T_STATIC,T_FINAL,T_PRIVATE,T_PROTECTED])) continue; if (!is_array($t)) break; }
        // name
        $k = $i + 1; while (is_array($tokens[$k]) && $tokens[$k][0] === T_WHITESPACE) $k++;
        if (!is_array($tokens[$k]) || $tokens[$k][0] !== T_STRING) continue; // closure
        $name = $tokens[$k][1]; $line = $tokens[$k][2];
        // body
        while ($k < $n && $tokens[$k] !== '{' && $tokens[$k] !== ';') $k++;
        if ($tokens[$k] === ';') continue;
        $depth = 0; $calls = [];
        for (; $k < $n; $k++) {
            $t = $tokens[$k];
            if ($t === '{' || (is_array($t) && in_array($t[0], [T_CURLY_OPEN, T_DOLLAR_OPEN_CURLY_BRACES]))) $depth++;
            elseif ($t === '}') { $depth--; if ($depth === 0) break; }
            elseif (is_array($t) && $t[0] === T_STRING && preg_match($checkRe, $t[1])) {
                // include preceding class/obj token for context
                $p = $k - 1; while (is_array($tokens[$p]) && $tokens[$p][0]===T_WHITESPACE) $p--;
                $prefix = '';
                if (is_array($tokens[$p]) && in_array($tokens[$p][0], [T_DOUBLE_COLON, T_OBJECT_OPERATOR])) {
                    $q = $p - 1; while (is_array($tokens[$q]) && $tokens[$q][0]===T_WHITESPACE) $q--;
                    $prefix = (is_array($tokens[$q]) ? $tokens[$q][1] : $tokens[$q]) . (is_array($tokens[$p]) ? $tokens[$p][1] : '');
                }
                $calls[] = $prefix . $t[1];
            }
        }
        $public = !in_array('private', $mods) && !in_array('protected', $mods);
        if (!$public || $name === '__construct' || $name === 'getInstance') continue;
        if (strpos($doc, '@ignore') !== false) continue;
        $flags = [];
        if (in_array('static', $mods)) $flags[] = 'static';
        if (preg_match('/@hide\w*/', $doc, $m)) $flags[] = $m[0];
        if (strpos($doc, '@internal') !== false) $flags[] = '@internal';
        printf("%s\t%s\t%d\t%s\t%s\n", $plugin, $name, $line, implode(',', $flags), implode(',', array_unique($calls)) ?: 'NONE');
    }
}
