<?php
// Usage: php api_catalog.php <matomo_root> > api_catalog.json
// Parses (does not execute) plugins/*/API.php; emits every HTTP-callable method with its parameters.
// Mirrors core/API/Proxy.php::checkIfMethodIsAvailable: public, not constructor/getInstance, no @ignore/@hide.
$root = rtrim($argv[1], '/');
$out = [];
foreach (glob("$root/plugins/*/API.php") as $file) {
    $plugin = basename(dirname($file));
    $t = token_get_all(file_get_contents($file));
    $n = count($t);
    for ($i = 0; $i < $n; $i++) {
        if (!is_array($t[$i]) || $t[$i][0] !== T_FUNCTION) continue;
        $mods = []; $doc = '';
        for ($j = $i - 1; $j >= 0; $j--) {
            $x = $t[$j];
            if (is_array($x) && in_array($x[0], [T_WHITESPACE, T_COMMENT])) continue;
            if (is_array($x) && $x[0] === T_DOC_COMMENT) { $doc = $x[1]; continue; }
            if (is_array($x) && in_array($x[0], [T_PUBLIC, T_PRIVATE, T_PROTECTED, T_STATIC, T_FINAL, T_ABSTRACT])) { $mods[] = strtolower($x[1]); continue; }
            if (is_array($x) && $x[0] === T_ATTRIBUTE) continue;
            if ($x === ']') { while ($j > 0 && !(is_array($t[$j]) && $t[$j][0] === T_ATTRIBUTE)) $j--; continue; }
            break;
        }
        $k = $i + 1; while (is_array($t[$k]) && $t[$k][0] === T_WHITESPACE) $k++;
        if ($t[$k] === '&') { $k++; while (is_array($t[$k]) && $t[$k][0] === T_WHITESPACE) $k++; }
        if (!is_array($t[$k]) || $t[$k][0] !== T_STRING) continue;
        $name = $t[$k][1];
        if (in_array('private', $mods) || in_array('protected', $mods)) continue;
        if (in_array($name, ['__construct', 'getInstance'])) continue;
        if (preg_match('/@ignore|@hide/', $doc)) continue;
        // parameters: walk the (...) list at depth 1
        while ($t[$k] !== '(') $k++;
        $depth = 0; $params = []; $cur = null; $seenDefault = false;
        for (; $k < $n; $k++) {
            $x = $t[$k];
            if ($x === '(' || $x === '[' || (is_array($x) && $x[0] === T_ATTRIBUTE)) { $depth++; continue; }
            if ($x === ')' || $x === ']') { $depth--; if ($depth === 0) break; continue; }
            if ($depth !== 1) continue;
            if (is_array($x) && $x[0] === T_VARIABLE) { $params[] = ['name' => substr($x[1], 1), 'required' => true]; $cur = count($params) - 1; }
            elseif ($x === '=' && $cur !== null) { $params[$cur]['required'] = false; }
            elseif ($x === ',') { $cur = null; }
        }
        $out[] = ['plugin' => $plugin, 'method' => $name, 'params' => $params];
    }
}
echo json_encode($out, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES), "\n";
