import type { Property } from '@/types/common'

/**
 * 过滤参数：移除default_args中存在的参数
 */
export function filterParameters(
  schema: Property,
  defaultArgs: Record<string, any>
): Property {
  if (schema.type !== 'object' || !schema.properties) {
    return schema
  }

  const filtered: Property = { ...schema }
  const filteredProperties: Record<string, Property> = {}

  for (const [key, value] of Object.entries(schema.properties)) {
    if (!(key in defaultArgs)) {
      filteredProperties[key] = value
    }
  }

  filtered.properties = filteredProperties

  // 更新required
  if (schema.required) {
    filtered.required = schema.required.filter(r => !(r in defaultArgs))
  }

  return filtered
}

/**
 * 获取必填参数列表
 */
export function getRequiredParams(
  schema: Property,
  defaultArgs: Record<string, any>
): string[] {
  if (!schema.required) return []
  return schema.required.filter(r => !(r in defaultArgs))
}

/**
 * 获取可选参数列表
 */
export function getOptionalParams(
  schema: Property,
  defaultArgs: Record<string, any>
): string[] {
  if (schema.type !== 'object' || !schema.properties) return []

  const required = new Set(schema.required || [])
  const optional: string[] = []

  for (const key of Object.keys(schema.properties)) {
    if (!required.has(key) && !(key in defaultArgs)) {
      optional.push(key)
    }
  }

  return optional
}

/**
 * 标准化anyOf类型：过滤null类型
 * 
 * 注意：如果有多个非null类型，保持anyOf不变，由组件处理类型选择
 */
export function normalizeAnyOf(schema: Property): Property {
  if (!schema.anyOf) return schema

  const nonNullTypes = schema.anyOf.filter(t => t.type !== 'null')

  // 如果只剩一个非null类型，直接使用该类型
  if (nonNullTypes.length === 1) {
    return nonNullTypes[0]
  }

  // 如果有多个非null类型，保持anyOf，让组件显示类型选择器
  if (nonNullTypes.length > 1) {
    return { ...schema, anyOf: nonNullTypes }
  }

  // 如果全是null，返回string作为fallback
  return { type: 'string' }
}

