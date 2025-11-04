find . -type f -name '*.json' -exec sh -c '
  tmp=$(mktemp) || exit              # 1. make a throw-away file
  if jq -f ../stripper.jq "$1" >"$tmp"; then   # 2. write filtered output there
      mv -- "$tmp" "$1"              # 3. atomically replace the original
  else                               #    (keeps perms & timestamps)
      echo "jq failed on $1" >&2
      rm -f -- "$tmp"                # 4. clean up on error
      exit 1
  fi
' _ {} \;
