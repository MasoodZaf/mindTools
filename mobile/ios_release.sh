#!/bin/zsh
# Build (archive) and optionally upload the iOS apps to App Store Connect / TestFlight.
#   mobile/ios_release.sh archive wordkit|calchive|all
#   mobile/ios_release.sh upload  wordkit|calchive|all
# Signing is Xcode automatic signing for team AV3N4A6AAR; uploads use the Apple ID signed in to Xcode.
# Raise CURRENT_PROJECT_VERSION (build number) in the Xcode project before every new upload.
set -euo pipefail
cd "$(dirname "$0")"
MODE=${1:?archive or upload}; WHICH=${2:-all}
APPS=(wordkit calchive); [[ $WHICH != all ]] && APPS=($WHICH)
mkdir -p release

for app in $APPS; do
  echo "\n=== $app: $MODE ==="
  if [[ $MODE == archive ]]; then
    (cd $app && npm run --silent www && npx cap sync ios)
    xcodebuild -project $app/ios/App/App.xcodeproj -scheme App -configuration Release \
      -destination 'generic/platform=iOS' -archivePath release/$app.xcarchive \
      -allowProvisioningUpdates archive | grep -E '^(\*\*|error:|.*warning: .*signing)' || true
    [[ -d release/$app.xcarchive ]] && echo "archived: mobile/release/$app.xcarchive"
  else
    xcodebuild -exportArchive -archivePath release/$app.xcarchive \
      -exportOptionsPlist ExportOptions-upload.plist -exportPath release/$app-export \
      -allowProvisioningUpdates | grep -E '^(\*\*|error:|Upload|Progress)|uploaded|EXPORT' || true
  fi
done
