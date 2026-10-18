// SPDX-License-Identifier: Apache-2.0
import Foundation

public struct BenchRecord: Codable, Equatable { public let id: Int64; public let title: String; public let active: Bool }
public struct BenchEnvelope: Codable, Equatable { public let records: [BenchRecord] }

// Local field projection; deliberately not attributed to the historical benchmark.
public struct TwitterResponse: Codable, Equatable {
    public let statuses: [TwitterStatus]
    public let search_metadata: TwitterSearch
}
public struct TwitterStatus: Codable, Equatable {
    public let metadata: TwitterMetadata
    public let created_at: String
    public let id: Int64
    public let id_str, text, source: String
    public let truncated: Bool
    public let in_reply_to_status_id: Int64?
    public let in_reply_to_status_id_str: String?
    public let in_reply_to_user_id: Int64?
    public let in_reply_to_user_id_str, in_reply_to_screen_name: String?
    public let user: TwitterUser
    public let retweet_count, favorite_count: Int64
    public let entities: TwitterEntities
    public let favorited, retweeted: Bool
    public let possibly_sensitive: Bool?
    public let lang: String
}
public struct TwitterMetadata: Codable, Equatable { public let result_type, iso_language_code: String }
public struct TwitterUser: Codable, Equatable {
    public let id: Int64
    public let id_str, name, screen_name, location, description: String
    public let url: String?
    public let `protected`: Bool
    public let followers_count, friends_count, listed_count: Int64
    public let created_at: String
    public let favourites_count: Int64
    public let utc_offset: Int64?
    public let time_zone: String?
    public let geo_enabled, verified: Bool
    public let statuses_count: Int64
    public let lang: String
    public let contributors_enabled, is_translator, is_translation_enabled: Bool
}
public struct TwitterEntities: Codable, Equatable {
    public let hashtags: [TwitterHashtag]
    public let symbols: [TwitterSymbol]
    public let urls: [TwitterURL]
    public let user_mentions: [TwitterMention]
}
public struct TwitterHashtag: Codable, Equatable { public let text: String; public let indices: [Int] }
public struct TwitterSymbol: Codable, Equatable { public let text: String; public let indices: [Int] }
public struct TwitterURL: Codable, Equatable { public let url, expanded_url, display_url: String; public let indices: [Int] }
public struct TwitterMention: Codable, Equatable { public let screen_name, name: String; public let id: Int64; public let id_str: String; public let indices: [Int] }
public struct TwitterSearch: Codable, Equatable {
    public let completed_in: Double
    public let max_id: Int64
    public let max_id_str, next_results, query, refresh_url: String
    public let count, since_id: Int64
    public let since_id_str: String
}
