import XCTest
weak var weakSuite: XCTestSuite?
do { let suite = XCTestSuite(name: "control"); weakSuite = suite }
print("suite-released=\(weakSuite == nil)")
