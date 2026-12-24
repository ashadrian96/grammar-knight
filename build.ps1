# Puts the whole game into one file: grammar-knight-offline.html
$r = "$PWD"; $utf8 = New-Object Text.UTF8Encoding $false
$h = [IO.File]::ReadAllText("$r\index.html")
foreach ($n in 'andika-400', 'andika-700', 'lilita') { $h = $h.Replace("url(lib/$n.woff2)", "url(data:font/woff2;base64," + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$r\lib\$n.woff2")) + ")") }
foreach ($s in 'lib/three.min.js', 'questions.js', 'audio.js', 'meshes.js', 'act.js', 'models.js', 'look.js', 'real.js', 'lessons.js', 'shows.js', 'laser.js', 'lib/peerjs.min.js', 'lib/qrcode.js', 'multi.js', 'turns.js', 'game.js') { $h = $h.Replace("<script src=`"$s`"></script>", "<script>`n" + [IO.File]::ReadAllText("$r\$s").Replace('</script', '<\/script') + "`n</script>") }
foreach ($s in 'real/all.js', 'real/w0.js', 'voice.js', 'music.js') { $h = $h.Replace("<script>more('$s')</script>", "<script>`n" + [IO.File]::ReadAllText("$r\$s") + "`n</script>") }
# The other four worlds: right after the first one, because the offline file cannot load them later
$w = ''; foreach ($s in 1..4) { $w += "<script>`n" + [IO.File]::ReadAllText("$r\real\w$s.js") + "`n</script>`n" }; $h = $h.Replace("<!-- worlds -->", $w)
$h = $h.Replace("<link rel=`"manifest`" href=`"manifest.webmanifest`">`n", '')
foreach ($n in 'icon-48', 'icon-192', 'apple-touch-icon') { $h = $h.Replace("href=`"icons/$n.png`"", "href=`"data:image/png;base64," + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$r\icons\$n.png")) + "`"") }
[IO.File]::WriteAllText("$r\grammar-knight-offline.html", $h, $utf8)