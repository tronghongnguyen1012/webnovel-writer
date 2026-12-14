export const GENRE_LABELS = {
    都市: 'Đô thị',
    玄幻: 'Huyền huyễn',
    仙侠: 'Tiên hiệp',
    修仙: 'Tu tiên',
    奇幻: 'Kỳ huyễn',
    科幻: 'Khoa huyễn',
    历史: 'Lịch sử',
    悬疑: 'Huyền nghi',
    游戏: 'Trò chơi',
    古言: 'Ngôn tình cổ đại',
    现言: 'Ngôn tình hiện đại',
    幻言: 'Huyễn ngôn',
    年代: 'Niên đại',
    种田: 'Điền văn',
    快穿: 'Xuyên nhanh',
    衍生: 'Đồng nhân',
    规则怪谈: 'Quy tắc quái đàm',
    克苏鲁: 'Cthulhu',
    无限流: 'Dòng vô hạn',
    系统流: 'Dòng hệ thống',
    高武: 'Cao võ',
    西幻: 'Tây huyễn',
    末世: 'Mạt thế',
    宫斗宅斗: 'Cung đấu trạch đấu',
    青春甜宠: 'Ngọt sủng thanh xuân',
    豪门总裁: 'Hào môn tổng tài',
    狗血言情: 'Ngôn tình cẩu huyết',
    替身文: 'Truyện thế thân',
    都市异能: 'Đô thị dị năng',
    都市日常: 'Đô thị đời thường',
    直播文: 'Truyện livestream',
    电竞: 'Thể thao điện tử',
    知乎短篇: 'Truyện ngắn Zhihu',
}

export function formatGenreLabel(genre) {
    const text = String(genre || '').trim()
    if (!text) return 'Chưa rõ thể loại'
    if (text.includes('+')) {
        return text
            .split('+')
            .map(part => GENRE_LABELS[part.trim()] || part.trim())
            .join(' + ')
    }
    return GENRE_LABELS[text] || text
}

function parseChapter(value) {
    const number = Number(value)
    return Number.isFinite(number) && number > 0 ? number : null
}

function parseRange(value) {
    const text = String(value || '').trim()
    if (!text.includes('-')) return null
    const [left, right] = text.split('-', 2)
    const start = parseChapter(left)
    const end = parseChapter(right)
    if (!start || !end || start > end) return null
    return { start, end }
}

export function getLatestChapter(projectInfo) {
    return parseChapter(projectInfo?.progress?.current_chapter) || 1
}

export function resolveVolumeForChapter(projectInfo, chapter) {
    const target = parseChapter(chapter)
    if (!target) return null

    const planned = Array.isArray(projectInfo?.progress?.volumes_planned)
        ? projectInfo.progress.volumes_planned
        : []

    for (const item of planned) {
        const volume = parseChapter(item?.volume)
        const range = parseRange(item?.chapters_range)
        if (volume && range && range.start <= target && target <= range.end) {
            return volume
        }
    }

    return null
}

export function groupChaptersByVolume(chapters, projectInfo) {
    const groups = new Map()

    for (const chapter of chapters || []) {
        const volume = resolveVolumeForChapter(projectInfo, chapter?.chapter)
        const key = volume || 0
        if (!groups.has(key)) {
            groups.set(key, {
                volume,
                label: volume ? `Quyển ${volume}` : 'Chưa phân quyển',
                totalWords: 0,
                chapterCount: 0,
                values: [],
            })
        }

        const bucket = groups.get(key)
        const wordCount = Number(chapter?.word_count || 0)
        bucket.totalWords += Number.isFinite(wordCount) ? wordCount : 0
        bucket.chapterCount += 1
        if (Number.isFinite(wordCount) && wordCount > 0) {
            bucket.values.push(wordCount)
        }
    }

    return [...groups.values()].sort((left, right) => {
        if (left.volume === null) return 1
        if (right.volume === null) return -1
        return (left.volume || 0) - (right.volume || 0)
    })
}
