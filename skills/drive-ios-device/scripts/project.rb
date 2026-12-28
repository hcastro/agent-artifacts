require 'xcodeproj'

# Build a standalone UI test bundle. The app under test is already on the phone.
project = Xcodeproj::Project.new('DeviceCheck.xcodeproj')
target = project.new_target(:ui_test_bundle, 'DeviceCheck', :ios, '18.0')
target.add_file_references([project.main_group.new_file('Check.swift')])
target.build_configurations.each do |config|
  config.build_settings.merge!(
    'PRODUCT_BUNDLE_IDENTIFIER' => File.read('bundle'),
    'DEVELOPMENT_TEAM' => File.read('team'),
    'CODE_SIGN_STYLE' => 'Automatic',
    'GENERATE_INFOPLIST_FILE' => 'YES',
    'SWIFT_VERSION' => '5.0',
    'TARGETED_DEVICE_FAMILY' => '1,2',
    'PRODUCT_NAME' => 'DeviceCheck'
  )
end
project.save
scheme = Xcodeproj::XCScheme.new
scheme.add_build_target(target)
scheme.add_test_target(target)
scheme.save_as(project.path, 'DeviceCheck', true)
