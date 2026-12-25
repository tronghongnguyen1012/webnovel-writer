import { startTransition, useEffect, useMemo, useRef, useState } from 'react'
import { useDashboardContext } from '../App.jsx'
import {
    fetchEntities,
    fetchRelationships,
    fetchRelationshipEvents,
    fetchStateChanges,
} from '../api.js'
import Badge from '../components/Badge.jsx'
import ChartWrapper from '../components/ChartWrapper.jsx'
import DataTable from '../components/DataTable.jsx'
import { formatChapterLabel, formatJSONText } from '../lib/format.js'
import { getLatestChapter } from '../lib/story.js'

const TYPE_COLORS = {
    'nhân vật': '#26a8ff',
    'thế lực': '#7f5af0',
    'địa điểm': '#2ec27e',
    'pháp bảo': '#f5a524',
}

const CATEGORY_NAMES = ['nhân vật', 'thế lực', 'địa điểm', 'khác']

const ENTITY_TYPE_LABELS = {
    'nhân vật': 'Nhân vật',
    'thế lực': 'Thế lực',
    'địa điểm': 'Địa điểm',
    'pháp bảo': 'Pháp bảo',
    'vật phẩm': 'Vật phẩm',
    'tổ chức': 'Tổ chức',
    'chiêu thức': 'Chiêu thức',
    'khác': 'Khác',
}

const ENTITY_TIER_LABELS = {
    'nhân vật chính': 'Nhân vật chính',
    'cốt lõi': 'Cốt lõi',
    'quan trọng': 'Quan trọng',
    'tuyến phụ': 'Tuyến phụ',
    'thứ yếu': 'Thứ yếu',
    'trang trí': 'Trang trí',
}

function capitalize(value) {
    const text = String(value)
    return text.charAt(0).toUpperCase() + text.slice(1)
}

function normalizeKey(value) {
    return String(value || '').normalize('NFC').trim().toLowerCase()
}

function getEntityTypeLabel(type) {
    if (!type) return 'Chưa rõ'
    return ENTITY_TYPE_LABELS[normalizeKey(type)] || capitalize(type)
}

function getEntityTierLabel(tier) {
    if (!tier) return '—'
    return ENTITY_TIER_LABELS[normalizeKey(tier)] || tier
}

function parsePositiveChapter(value) {
    const number = Number(value)
    return Number.isFinite(number) && number > 0 ? number : null
}

function resolveCategory(type) {
    const key = normalizeKey(type)
    return CATEGORY_NAMES.includes(key) ? key : 'khác'
}

function buildGraphData(entities, relationships, events, currentChapter) {
    const eventRows = [...events]
        .filter(row => (parsePositiveChapter(row.chapter) || 0) <= currentChapter)
        .sort((left, right) => (parsePositiveChapter(left.chapter) || 0) - (parsePositiveChapter(right.chapter) || 0))

    const latestEventByPair = new Map()
    for (const row of eventRows) {
        if (!row?.from_entity || !row?.to_entity) continue
        latestEventByPair.set(`${row.from_entity}|${row.to_entity}`, row)
    }

    const baseRelationships = [...relationships]
        .filter(row => (parsePositiveChapter(row.chapter) || 0) <= currentChapter)
        .sort((left, right) => (parsePositiveChapter(left.chapter) || 0) - (parsePositiveChapter(right.chapter) || 0))

    const linkMap = new Map()
    for (const row of baseRelationships) {
        if (!row?.from_entity || !row?.to_entity) continue
        const key = `${row.from_entity}|${row.to_entity}`
        linkMap.set(key, row)
    }
    for (const [key, row] of latestEventByPair.entries()) {
        linkMap.set(key, row)
    }

    const visibleEntityMap = new Map()
    for (const entity of entities) {
        const firstAppearance = parsePositiveChapter(entity?.first_appearance)
        if (!firstAppearance || firstAppearance <= currentChapter) {
            visibleEntityMap.set(entity.id, entity)
        }
    }

    for (const row of linkMap.values()) {
        const fromEntity = entities.find(entity => entity.id === row.from_entity)
        const toEntity = entities.find(entity => entity.id === row.to_entity)
        if (fromEntity) visibleEntityMap.set(fromEntity.id, fromEntity)
        if (toEntity) visibleEntityMap.set(toEntity.id, toEntity)
    }

    const nodes = [...visibleEntityMap.values()].map(entity => {
        const category = resolveCategory(entity.type)
        return {
            id: entity.id,
            name: entity.canonical_name || entity.id,
            value: entity.tier || '',
            category: CATEGORY_NAMES.indexOf(category),
            symbolSize: entity.is_protagonist ? 34 : entity.tier === 'S' ? 30 : entity.tier === 'A' ? 26 : 22,
            itemStyle: {
                color: entity.is_protagonist ? '#f5a524' : TYPE_COLORS[category] || '#00b8d4',
                borderColor: '#2a220f',
                borderWidth: 2,
            },
            label: {
                show: true,
                color: '#2a220f',
                fontSize: 11,
                fontWeight: 600,
            },
            type: entity.type,
            firstAppearance: entity.first_appearance,
        }
    })

    const links = [...linkMap.values()]
        .filter(row => visibleEntityMap.has(row.from_entity) && visibleEntityMap.has(row.to_entity))
        .map(row => ({
            source: row.from_entity,
            target: row.to_entity,
            name: row.description || row.event_type || row.type || 'Liên kết',
            lineStyle: {
                color: '#8f7f5c',
                width: 2,
                curveness: 0.1,
            },
            label: {
                show: true,
                color: '#5d5035',
                fontSize: 11,
            },
        }))

    return { nodes, links }
}

function buildGraphOption(data) {
    const categoryLabels = CATEGORY_NAMES.map(getEntityTypeLabel)
    return {
        tooltip: {
            formatter: params => {
                if (params.dataType === 'edge') {
                    return params.data?.name || 'Quan hệ'
                }
                return `${params.data?.name || 'Thực thể'}<br/>${getEntityTypeLabel(params.data?.type)}`
            },
        },
        legend: {
            bottom: 0,
            data: categoryLabels,
        },
        series: [
            {
                type: 'graph',
                layout: 'force',
                roam: true,
                symbol: 'rect',
                animationDuration: 300,
                animationEasingUpdate: 'cubicOut',
                categories: CATEGORY_NAMES.map(name => ({
                    name: getEntityTypeLabel(name),
                    itemStyle: { color: TYPE_COLORS[name] || '#00b8d4' },
                })),
                force: {
                    repulsion: 360,
                    edgeLength: [120, 200],
                    gravity: 0.08,
                },
                lineStyle: {
                    color: '#8f7f5c',
                    width: 2,
                    curveness: 0.1,
                },
                edgeLabel: {
                    show: true,
                    formatter: params => params.data?.name || '',
                    color: '#5d5035',
                    fontSize: 11,
                },
                emphasis: {
                    focus: 'adjacency',
                    label: { show: true },
                },
                data: data.nodes,
                links: data.links,
            },
        ],
    }
}

function TypeFilter({ options, value, onChange }) {
    return (
        <div className="filter-group">
            <button
                type="button"
                className={`filter-btn ${value === '' ? 'active' : ''}`.trim()}
                onClick={() => onChange('')}
            >
                Tất cả
            </button>
            {options.map(option => (
                <button
                    key={option.value}
                    type="button"
                    className={`filter-btn ${value === option.value ? 'active' : ''}`.trim()}
                    onClick={() => onChange(option.value)}
                >
                    {option.label}
                </button>
            ))}
        </div>
    )
}

function EntityListTable({ rows, selectedId, onSelect }) {
    if (!rows.length) {
        return (
            <div className="empty-state">
                <p>Chưa có dữ liệu thực thể</p>
            </div>
        )
    }

    return (
        <div className="table-wrap">
            <table className="data-table entity-table">
                <thead>
                    <tr>
                        <th>Tên</th>
                        <th>Loại</th>
                        <th>Cấp bậc</th>
                        <th>Xuất hiện đầu</th>
                        <th>Xuất hiện cuối</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map(entity => (
                        <tr
                            key={entity.id}
                            className={`entity-row ${selectedId === entity.id ? 'selected' : ''}`.trim()}
                            onClick={() => onSelect(entity)}
                        >
                            <td className={`entity-name ${entity.is_protagonist ? 'protagonist' : ''}`.trim()}>
                                {entity.canonical_name}
                            </td>
                            <td>
                                <Badge tone="blue">{getEntityTypeLabel(entity.type)}</Badge>
                            </td>
                            <td>{getEntityTierLabel(entity.tier)}</td>
                            <td>{formatChapterLabel(entity.first_appearance)}</td>
                            <td>{formatChapterLabel(entity.last_appearance)}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    )
}

export default function CharactersPage() {
    const { projectInfo, refreshToken } = useDashboardContext()
    const [tab, setTab] = useState('list')
    const [entities, setEntities] = useState([])
    const [relationships, setRelationships] = useState([])
    const [relationshipEvents, setRelationshipEvents] = useState([])
    const [typeFilter, setTypeFilter] = useState('')
    const [selected, setSelected] = useState(null)
    const [changes, setChanges] = useState([])
    const [playing, setPlaying] = useState(false)
    const latestChapter = getLatestChapter(projectInfo)
    const [graphChapter, setGraphChapter] = useState(latestChapter)

    useEffect(() => {
        setGraphChapter(latestChapter)
    }, [latestChapter, refreshToken])

    useEffect(() => {
        let cancelled = false

        Promise.allSettled([
            fetchEntities(),
            fetchRelationships({ limit: 1000 }),
            fetchRelationshipEvents({ limit: 5000 }),
        ]).then(results => {
            if (cancelled) return

            const entityRows = results[0].status === 'fulfilled' ? results[0].value : []
            setEntities(entityRows)
            setRelationships(results[1].status === 'fulfilled' ? results[1].value : [])
            setRelationshipEvents(results[2].status === 'fulfilled' ? results[2].value : [])

            if (entityRows.length) {
                setSelected(current => current || entityRows[0])
            }
        })

        return () => {
            cancelled = true
        }
    }, [refreshToken])

    useEffect(() => {
        if (!selected?.id) {
            setChanges([])
            return
        }

        let cancelled = false
        fetchStateChanges({ entity: selected.id, limit: 30 })
            .then(payload => {
                if (!cancelled) {
                    setChanges(payload)
                }
            })
            .catch(() => {
                if (!cancelled) {
                    setChanges([])
                }
            })

        return () => {
            cancelled = true
        }
    }, [selected])

    const advanceGraphRef = useRef(null)
    advanceGraphRef.current = () => {
        setGraphChapter(current => {
            if (current >= latestChapter) {
                setPlaying(false)
                return latestChapter
            }
            return Math.min(latestChapter, current + 5)
        })
    }

    useEffect(() => {
        if (!playing) return undefined
        const timer = window.setInterval(() => advanceGraphRef.current(), 120)
        return () => window.clearInterval(timer)
    }, [playing])

    const types = useMemo(() => {
        return [...new Set(entities.map(entity => entity.type).filter(Boolean))].sort()
    }, [entities])

    const typeOptions = useMemo(() => {
        return types.map(type => ({ value: type, label: getEntityTypeLabel(type) }))
    }, [types])

    const filteredEntities = useMemo(() => {
        return typeFilter ? entities.filter(entity => entity.type === typeFilter) : entities
    }, [entities, typeFilter])

    useEffect(() => {
        if (selected && filteredEntities.some(entity => entity.id === selected.id)) return
        setSelected(filteredEntities[0] || null)
    }, [filteredEntities, selected])

    const graphData = useMemo(() => {
        return buildGraphData(entities, relationships, relationshipEvents, graphChapter)
    }, [entities, graphChapter, relationshipEvents, relationships])

    return (
        <section className="dashboard-page">
            <header className="page-header">
                <h2>Từ điển nhân vật</h2>
                <Badge tone="green">{filteredEntities.length} / {entities.length} thực thể</Badge>
            </header>

            <TypeFilter options={typeOptions} value={typeFilter} onChange={setTypeFilter} />

            <div className="tab-strip">
                <button
                    type="button"
                    className={`tab-btn ${tab === 'list' ? 'active' : ''}`.trim()}
                    onClick={() => setTab('list')}
                >
                    Danh sách thực thể
                </button>
                <button
                    type="button"
                    className={`tab-btn ${tab === 'graph' ? 'active' : ''}`.trim()}
                    onClick={() => setTab('graph')}
                >
                    Đồ thị quan hệ
                </button>
            </div>

            {tab === 'list' ? (
                <div className="split-layout">
                    <div className="split-main">
                        <article className="card">
                            <div className="card-header">
                                <div>
                                    <div className="section-label">ENTITY INDEX</div>
                                    <div className="card-title">Danh sách thực thể</div>
                                </div>
                                <Badge tone="cyan">{typeFilter ? getEntityTypeLabel(typeFilter) : 'Tất cả loại'}</Badge>
                            </div>
                            <EntityListTable
                                rows={filteredEntities}
                                selectedId={selected?.id}
                                onSelect={setSelected}
                            />
                        </article>
                    </div>

                    <div className="split-side">
                        <article className="card sticky-card">
                            <div className="card-header">
                                <div>
                                    <div className="section-label">ENTITY DETAIL</div>
                                    <div className="card-title">{selected?.canonical_name || 'Chưa chọn thực thể'}</div>
                                </div>
                                {selected?.tier ? <Badge tone="purple">{getEntityTierLabel(selected.tier)}</Badge> : null}
                            </div>
                            {selected ? (
                                <div className="entity-detail">
                                    <p><strong>Loại: </strong>{getEntityTypeLabel(selected.type)}</p>
                                    <p><strong>ID: </strong><code>{selected.id}</code></p>
                                    <p><strong>Xuất hiện đầu: </strong>{formatChapterLabel(selected.first_appearance)}</p>
                                    <p><strong>Xuất hiện cuối: </strong>{formatChapterLabel(selected.last_appearance)}</p>
                                    {selected.desc ? <p className="entity-desc">{selected.desc}</p> : null}
                                    {selected.current_json ? (
                                        <div className="entity-current-block">
                                            <div className="mini-label">CURRENT STATE</div>
                                            <pre className="code-block">{formatJSONText(selected.current_json)}</pre>
                                        </div>
                                    ) : null}
                                </div>
                            ) : (
                                <div className="empty-state compact">
                                    <p>Chọn một thực thể ở bên trái để xem chi tiết</p>
                                </div>
                            )}

                            <div className="detail-divider" />

                            <div className="card-header compact-header">
                                <div>
                                    <div className="section-label">STATE CHANGES</div>
                                    <div className="card-title">Lịch sử biến đổi trạng thái</div>
                                </div>
                                <Badge tone="amber">{changes.length} mục</Badge>
                            </div>
                            <DataTable
                                columns={[
                                    {
                                        key: 'chapter',
                                        label: 'Chương',
                                        render: row => formatChapterLabel(row.chapter),
                                    },
                                    { key: 'field', label: 'Trường' },
                                    {
                                        key: 'change',
                                        label: 'Biến đổi',
                                        render: row => `${row.old_value ?? '—'} → ${row.new_value ?? '—'}`,
                                    },
                                ]}
                                rows={changes}
                                rowKey={(row, index) => `${row.entity_id || 'entity'}-${row.chapter || 0}-${index}`}
                                pageSize={6}
                                emptyText="Chưa có lịch sử biến đổi trạng thái"
                                minWidth={420}
                            />
                        </article>
                    </div>
                </div>
            ) : (
                <article className="card">
                    <div className="card-header">
                        <div>
                            <div className="section-label">RELATION GRAPH</div>
                            <div className="card-title">Đồ thị quan hệ</div>
                        </div>
                        <Badge tone="blue">ECharts graph · Đồ thị lực đẩy · Dòng thời gian</Badge>
                    </div>

                    <div className="graph-toolbar">
                        <button
                            type="button"
                            className="page-btn icon-btn"
                            onClick={() => {
                                if (playing) {
                                    setPlaying(false)
                                    return
                                }
                                if (graphChapter >= latestChapter) {
                                    setGraphChapter(1)
                                }
                                setPlaying(true)
                            }}
                        >
                            {playing ? 'Tạm dừng' : 'Phát'}
                        </button>
                        <span className="range-label">Chương 1</span>
                        <input
                            className="timeline-slider"
                            type="range"
                            min="1"
                            max={String(latestChapter)}
                            value={graphChapter}
                            onChange={event => {
                                const nextChapter = Number(event.target.value)
                                startTransition(() => {
                                    setGraphChapter(nextChapter)
                                })
                            }}
                        />
                        <span className="range-label">{formatChapterLabel(latestChapter)}</span>
                        <Badge tone="blue">{formatChapterLabel(graphChapter)}</Badge>
                        <Badge tone="green">{graphData.nodes.length} nút</Badge>
                        <Badge tone="purple">{graphData.links.length} quan hệ</Badge>
                    </div>

                    {graphData.nodes.length ? (
                        <ChartWrapper
                            className="tall"
                            height={420}
                            option={buildGraphOption(graphData)}
                        />
                    ) : (
                        <div className="empty-state">
                            <p>Không có quan hệ hiển thị trong khoảng chương hiện tại</p>
                        </div>
                    )}
                </article>
            )}
        </section>
    )
}
