import XCTest
weak var weakSuite: XCTestSuite?
do { let suite = XCTestSuite(name: "control"); weakSuite = suite; suite.run() }
print("suite-released=\(weakSuite == nil)")
